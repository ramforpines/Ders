"""Turkce okunus yazimini (eç ti ti pi) orijinal yazima cevirir. Ingilizce tabanli cok dilli sesler (Ava, Emma) icin."""
import re
M = {
 "di di os":"DDoS","di ar dos":"DRDoS","o es ay":"OSI","si ay ey":"CIA","ti si pi ay pi":"TCP/IP",
 "eç ti ti pi es":"HTTPS","eç ti ti pi":"HTTP","di eç si pi":"DHCP","di en es":"DNS","ti si pi":"TCP","yu di pi":"UDP",
 "ay si em pi":"ICMP","ay ci em pi":"IGMP","ay pi sek":"IPsec","ay pi es":"IPS","ay di es":"IDS","ay pi":"IP",
 "ef ti pi":"FTP","es em ti pi":"SMTP","es en em pi":"SNMP","en ti pi":"NTP","es ti pi":"STP","vi ti pi":"VTP",
 "bi pi di yu":"BPDU","bi ci pi":"BGP","es es el":"SSL","ti el es":"TLS","eks es es":"XSS","es kü el":"SQL",
 "yu ar el":"URL","pi ti ar":"PTR","di el el":"DLL","vi pi en":"VPN","di el pi":"DLP","yu ti pi":"UTP",
 "em di beş":"MD5","şa bir":"SHA-1","ey pi ti":"APT","ey i ti":"AET","en di ey":"NDA","dabılyu pi ey iki":"WPA2",
 "amplifikeyşın":"amplification","fişing":"phishing","hishing":"phishing","injekşın":"injection","maym":"MIME",
 "sloloris":"Slowloris","slov rid":"Slow Read","netbayos":"NetBIOS","börtdey":"birthday","mek":"MAC","arp":"ARP",
 "reflekşın":"reflection",
}
_keys = sorted(M, key=len, reverse=True)
_re = re.compile(r"(?<!\w)(" + "|".join(re.escape(k) for k in _keys) + r")(?!\w)", re.IGNORECASE)
def cevir(t):
    t = re.sub(r"(?<!\w)Dos(?!\w)", "DoS", t)
    return _re.sub(lambda m: M[m.group(1).lower()], t, t) if False else _re.sub(lambda m: M[m.group(1).lower().replace("İ","i")], t)
