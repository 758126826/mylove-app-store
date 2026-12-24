#!/usr/bin/env python3
"""APK 静态验真：解析二进制 AndroidManifest.xml（包名/版本/SDK/权限）、
ABI 目录、签名证书 SHA256（APK Signing Block v2/v3，兜底 META-INF 经 openssl）。
纯静态解析，绝不执行包内代码。"""
import hashlib, struct, subprocess, zipfile

def _string_pool(data, off):
    # ResStringPool_header: type(2) headerSize(2) size(4) stringCount(4) styleCount(4) flags(4) stringsStart(4) stylesStart(4)
    _t, _hs, _size, count, _sc, flags, strings_start, _ss = struct.unpack_from("<HHIIIIII", data, off)
    utf8 = bool(flags & 0x100)
    offsets = struct.unpack_from("<%dI" % count, data, off + 28)
    out = []
    base = off + strings_start
    for o in offsets:
        p = base + o
        try:
            if utf8:
                # u8len(变长) + u16len(变长) + bytes
                def vlen(p):
                    b = data[p]
                    return ((b & 0x7F) << 8 | data[p + 1], p + 2) if b & 0x80 else (b, p + 1)
                _n, p = vlen(p)
                n, p = vlen(p)
                out.append(data[p:p + n].decode("utf-8", "ignore"))
            else:
                n = struct.unpack_from("<H", data, p)[0]; p += 2
                if n & 0x8000:
                    n = ((n & 0x7FFF) << 16) | struct.unpack_from("<H", data, p)[0]; p += 2
                out.append(data[p:p + n * 2].decode("utf-16le", "ignore"))
        except Exception:
            out.append("")
    return out

def parse_manifest(data):
    """返回 dict: package/versionCode/versionName/minSdk/targetSdk/permissions"""
    info = {"package": "", "versionCode": None, "versionName": "",
            "minSdk": None, "targetSdk": None, "permissions": []}
    if len(data) < 8:
        return info
    strings = []
    off = 8  # 跳过文件头 ResXMLTree_header
    while off + 8 <= len(data):
        ctype, header_size, size = struct.unpack_from("<HHI", data, off)
        if size < 8:
            break
        if ctype == 0x0001:  # STRING_POOL
            strings = _string_pool(data, off)
        elif ctype == 0x0102:  # START_ELEMENT
            # header(16) + lineNumber(4)+comment(4)+ns(4)+name(4)+attrStart(2)+attrSize(2)+attrCount(2)+...
            try:
                name_idx = struct.unpack_from("<I", data, off + 20)[0]
                attr_start, attr_size, attr_count = struct.unpack_from("<HHH", data, off + 24)
                el = strings[name_idx] if name_idx < len(strings) else ""
                attrs = {}
                for i in range(attr_count):
                    a = off + 16 + attr_start + i * attr_size
                    _ns, aname, raw = struct.unpack_from("<III", data, a)
                    _vsize, _res0, vtype, vdata = struct.unpack_from("<HBBI", data, a + 12)
                    key = strings[aname] if aname < len(strings) else ""
                    if raw != 0xFFFFFFFF and raw < len(strings):
                        val = strings[raw]
                    elif vtype == 0x03 and vdata < len(strings):  # STRING
                        val = strings[vdata]
                    elif vtype in (0x10, 0x11):  # INT_DEC / INT_HEX
                        val = vdata
                    elif vtype == 0x12:  # BOOLEAN
                        val = bool(vdata)
                    else:
                        val = vdata
                    attrs[key] = val
                if el == "manifest":
                    info["package"] = str(attrs.get("package") or "")
                    vc = attrs.get("versionCode")
                    info["versionCode"] = vc if isinstance(vc, int) else None
                    info["versionName"] = str(attrs.get("versionName") or "")
                elif el == "uses-sdk":
                    for k, dst in (("minSdkVersion", "minSdk"), ("targetSdkVersion", "targetSdk")):
                        v = attrs.get(k)
                        if isinstance(v, int):
                            info[dst] = v
                elif el in ("uses-permission", "uses-permission-sdk-23"):
                    p = str(attrs.get("name") or "")
                    if p:
                        info["permissions"].append(p)
            except Exception:
                pass
        off += size
    return info

def _certs_from_signing_block(raw):
    """APK Signing Block v2(0x7109871a)/v3(0xf05368c0) 证书提取。"""
    certs = []
    try:
        # EOCD 定位中央目录偏移
        eocd = raw.rfind(b"PK\x05\x06")
        if eocd < 0:
            return certs
        cd_off = struct.unpack_from("<I", raw, eocd + 16)[0]
        if cd_off < 24 or raw[cd_off - 16:cd_off] != b"APK Sig Block 42":
            return certs
        block_size = struct.unpack_from("<Q", raw, cd_off - 24)[0]
        start = cd_off - block_size - 8
        p = start + 8
        end = cd_off - 24
        while p + 12 <= end:
            pair_len = struct.unpack_from("<Q", raw, p)[0]
            pair_id = struct.unpack_from("<I", raw, p + 8)[0]
            val = raw[p + 12:p + 8 + pair_len]
            if pair_id in (0x7109871A, 0xF05368C0, 0x1B93AD61):
                # signers: len-prefixed 序列; signer: signedData(len-prefixed) 内含 digests/certs
                def seq(b):
                    out, q = [], 0
                    while q + 4 <= len(b):
                        n = struct.unpack_from("<I", b, q)[0]
                        out.append(b[q + 4:q + 4 + n]); q += 4 + n
                    return out
                for signer in seq(val):
                    parts = seq(signer)
                    if not parts:
                        continue
                    sd = seq(parts[0])  # digests, certificates, ...
                    if len(sd) >= 2:
                        for cert in seq(sd[1]):
                            if cert:
                                certs.append(hashlib.sha256(cert).hexdigest())
            p += 8 + pair_len
    except Exception:
        pass
    return certs

def _certs_from_meta_inf(zf):
    certs = []
    for name in zf.namelist():
        if re_match_meta(name):
            try:
                data = zf.read(name)
                open("/tmp/_cert.p7b", "wb").write(data)
                p = subprocess.run(["openssl", "pkcs7", "-inform", "DER", "-in", "/tmp/_cert.p7b",
                                    "-print_certs", "-out", "/tmp/_cert.pem"],
                                   capture_output=True, timeout=30)
                if p.returncode != 0:
                    continue
                p = subprocess.run(["openssl", "x509", "-in", "/tmp/_cert.pem", "-noout",
                                    "-fingerprint", "-sha256"], capture_output=True, text=True, timeout=30)
                m = [x for x in p.stdout.split("=") if ":" in x]
                if m:
                    certs.append(m[-1].strip().replace(":", "").lower())
            except Exception:
                pass
    return certs

def re_match_meta(name):
    u = name.upper()
    return u.startswith("META-INF/") and (u.endswith(".RSA") or u.endswith(".DSA") or u.endswith(".EC"))

def apk_info(path):
    """path 为 APK 文件路径，返回验真 dict（失败字段为空，不编造）。"""
    info = {"package": "", "versionName": "", "versionCode": None, "minSdk": None,
            "targetSdk": None, "abi": [], "permissions": [], "certSha256": []}
    try:
        raw = open(path, "rb").read()
        zf = zipfile.ZipFile(path)
    except Exception:
        return info
    names = zf.namelist()
    if "AndroidManifest.xml" in names:
        try:
            info.update({k: v for k, v in parse_manifest(zf.read("AndroidManifest.xml")).items() if v})
        except Exception:
            pass
    abis = sorted({n.split("/")[1] for n in names if n.startswith("lib/") and len(n.split("/")) > 2})
    info["abi"] = abis
    certs = _certs_from_signing_block(raw) or _certs_from_meta_inf(zf)
    info["certSha256"] = sorted(set(certs))
    return info

if __name__ == "__main__":
    import json, sys
    print(json.dumps(apk_info(sys.argv[1]), ensure_ascii=False, indent=1))
