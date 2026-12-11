#!/usr/bin/env python3
"""IP 纯净度检测小工具（命令行版）

用法：
    python3 ip-check.py 8.8.8.8
    python3 ip-check.py            # 查自己的出口 IP
    python3 ip-check.py 1.1.1.1 8.8.8.8

数据来源：免费的 ipquery.io，不用 key，支持 HTTPS。
评分只是参考估计，不能保证一定不被封号。
"""
import ipaddress
import json
import sys
import urllib.parse
import urllib.request


def is_private_ip(ip):
    try:
        addr = ipaddress.ip_address(ip.strip())
    except ValueError:
        return False
    return (
        addr.is_private
        or addr.is_loopback
        or addr.is_link_local
        or addr.is_reserved
        or addr.is_multicast
        or addr.is_unspecified
    )


def fetch_ip(ip=None):
    # 注意：api.ipquery.io/ 不带参数时只返回纯文本 IP，不是 JSON，
    # 所以查自己的 IP 要加 ?format=json，否则 json 解析会报错。
    base = "https://api.ipquery.io/"
    url = base + urllib.parse.quote(ip) + "?format=json" if ip else base + "?format=json"
    req = urllib.request.Request(url, headers={"User-Agent": "ip-purity-checker/1.0"})
    with urllib.request.urlopen(req, timeout=15) as resp:
        text = resp.read().decode("utf-8").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        # 兼容纯文本 IP 的返回：先拿到 IP，再用它查一次 JSON
        if text:
            return fetch_ip(text)
        raise


def calc_score(d):
    score = 100
    reasons = []
    risk = d.get("risk", {})
    if risk.get("is_datacenter"):
        score -= 40
        reasons.append("机房 / 托管 IP，-40")
    if risk.get("is_proxy"):
        score -= 30
        reasons.append("检测到代理，-30")
    if risk.get("is_vpn"):
        score -= 25
        reasons.append("检测到 VPN，-25")
    if risk.get("is_tor"):
        score -= 40
        reasons.append("检测到 Tor，-40")
    if risk.get("is_mobile"):
        score -= 10
        reasons.append("移动网络，-10")
    rs = risk.get("risk_score")
    if isinstance(rs, (int, float)) and rs >= 50:
        score -= 20
        reasons.append("风险分高，-20")
    elif isinstance(rs, (int, float)) and rs >= 25:
        score -= 10
        reasons.append("风险分偏高，-10")
    hay = " ".join([d.get("isp", {}).get("isp", ""), d.get("isp", {}).get("org", "")]).lower()
    if any(k in hay for k in ("datacenter", "hosting", "cloud", "vps", "server")) and not risk.get("is_datacenter"):
        score -= 15
        reasons.append("ISP 名字像机房，-15")
    loc = d.get("location", {})
    if (loc.get("country_code") or "").upper() == "CN" or loc.get("country") == "China":
        score = min(score, 20)
        reasons.append("中国 IP，Claude 不支持该地区")
    return max(0, score), reasons


def verdict(score, d=None):
    if d:
        loc = d.get("location", {})
        if (loc.get("country_code") or "").upper() == "CN" or loc.get("country") == "China":
            return "不适合（中国 IP）"
    if score >= 90:
        return "很纯净"
    if score >= 70:
        return "良好"
    if score >= 50:
        return "一般"
    return "风险高"


def check_one(ip):
    if ip and is_private_ip(ip):
        print(f"{ip}: 这是内网地址（比如校园网、家里路由器分的地址），不是公网 IP，")
        print("Claude 根本看不到它，不能用来判断能不能上 Claude。")
        print("想查真正上网用的出口 IP，直接运行 python3 ip-check.py（不带参数）。")
        return 1
    d = fetch_ip(ip)
    if d.get("error"):
        print(f"{ip or '我的 IP'}: 查失败：{d.get('message', '未知错误')}")
        return 1
    risk = d.get("risk", {})
    loc = d.get("location", {})
    isp = d.get("isp", {})
    if not loc.get("country") and not isp.get("isp") and (isp.get("asn") in ("AS0", "", None)):
        print(f"{d.get('ip')}: 接口查不到这个 IP 的归属信息（国家、ISP 都是空的），")
        print("很可能是内网 IP，无法判断，别信这个分。")
        return 1
    score, reasons = calc_score(d)
    print(f"IP: {d.get('ip')}")
    print(f"国家 / 城市: {loc.get('country', '-')} {loc.get('state', '')} {loc.get('city', '')}")
    print(f"ISP: {isp.get('isp', '-')}")
    print(f"组织: {isp.get('org', '-')}")
    print(f"ASN: {isp.get('asn', '-')}")
    print(f"时区: {loc.get('timezone', '-')}")
    print(f"风险分: {risk.get('risk_score', '-')}")
    print(f"机房 IP: {'是' if risk.get('is_datacenter') else '否'}")
    print(f"代理: {'是' if risk.get('is_proxy') else '否'}")
    print(f"VPN: {'是' if risk.get('is_vpn') else '否'}")
    print(f"Tor: {'是' if risk.get('is_tor') else '否'}")
    print(f"移动网络: {'是' if risk.get('is_mobile') else '否'}")
    print(f"纯净度: {score} 分（{verdict(score, d)}）")
    if reasons:
        print("扣分原因: " + "；".join(reasons))
    print()
    return 0


def main(argv):
    ips = argv[1:] or [None]
    code = 0
    for ip in ips:
        try:
            code |= check_one(ip)
        except Exception as e:  # noqa: BLE001 - 给用户看 plain 错误
            print(f"{ip or '我的 IP'}: 查失败：{e}")
            code = 1
    return code


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
