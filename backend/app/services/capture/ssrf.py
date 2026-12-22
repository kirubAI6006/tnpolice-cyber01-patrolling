"""SSRF guard. Call for initial URL and for every redirect hop."""
import ipaddress, socket
from urllib.parse import urlsplit

BLOCKED_HOSTS = {"localhost", "metadata.google.internal", "metadata", "instance-data"}
ALLOWED_PORTS = {None, 80, 443}


class UnsafeURL(ValueError):
    pass


def _ip_ok(ip: ipaddress._BaseAddress) -> bool:
    return not (ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_multicast
                or ip.is_reserved or ip.is_unspecified or (ip.version == 6 and ip.ipv4_mapped
                and not _ip_ok(ip.ipv4_mapped)) or str(ip) == "169.254.169.254")


def assert_public_url(url: str, resolve: bool = True) -> str:
    p = urlsplit(url.strip())
    if p.scheme not in ("http", "https"):
        raise UnsafeURL("SCHEME_NOT_ALLOWED")
    if p.username or p.password:
        raise UnsafeURL("CREDENTIALS_IN_URL")
    host = (p.hostname or "").rstrip(".").lower()
    if not host or host in BLOCKED_HOSTS or host.endswith(".local") or host.endswith(".internal"):
        raise UnsafeURL("HOST_BLOCKED")
    try:
        port = p.port
    except ValueError:
        raise UnsafeURL("BAD_PORT")
    if port not in ALLOWED_PORTS:
        raise UnsafeURL("PORT_NOT_ALLOWED")
    try:
        ip = ipaddress.ip_address(host)
    except ValueError:
        ip = None
    if ip is not None:
        if not _ip_ok(ip):
            raise UnsafeURL("PRIVATE_OR_RESERVED_IP")
        return url
    if host.isdigit() or host.startswith("0x"):
        raise UnsafeURL("OBFUSCATED_IP")
    if resolve:
        try:
            infos = socket.getaddrinfo(host, port or 443, proto=socket.IPPROTO_TCP)
        except socket.gaierror:
            raise UnsafeURL("DNS_FAILURE")
        for info in infos:
            if not _ip_ok(ipaddress.ip_address(info[4][0])):
                raise UnsafeURL("RESOLVES_TO_PRIVATE_IP")
    return url
