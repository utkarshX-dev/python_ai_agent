from urllib.parse import urlparse, urljoin

from bs4 import BeautifulSoup
from ddgs import DDGS
import ipaddress
import requests
import socket


def web_fetch(url: str):
    """Fetch a webpage and extract readable text."""
    try:
        parsed_url = urlparse(url)

        if parsed_url.scheme not in ("http", "https"):
            return {"error": "Only HTTP and HTTPS URLs are allowed."}

        if not parsed_url.hostname:
            return {"error": "Invalid URL."}

        if parsed_url.username or parsed_url.password:
            return {"error": "URLs containing credentials are not allowed."}

        hostname = parsed_url.hostname

        try:
            ipaddress.ip_address(hostname)
            addresses = [hostname]
        except ValueError:
            addresses = list({
                info[4][0]
                for info in socket.getaddrinfo(hostname, None)
            })

        if not addresses:
            return {"error": "Unable to resolve hostname."}

        for address in addresses:
            ip = ipaddress.ip_address(address)

            if not ip.is_global:
                return {"error": "Private or internal URLs are not allowed."}

        response = requests.get(
            url,
            timeout=15,
            headers={
                "User-Agent": (
                    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                    "AppleWebKit/537.36 (KHTML, like Gecko) "
                    "Chrome/131.0.0.0 Safari/537.36"
                ),
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "en-US,en;q=0.9"
            },
            allow_redirects=False,
            stream=True
        )

        if 300 <= response.status_code < 400:
            return {
                "error": "The webpage redirected. Redirect handling is disabled.",
                "status_code": response.status_code,
                "redirect_url": response.headers.get("Location")
            }

        if response.status_code in (401, 403):
            return {
                "error": "Website denied access to automated requests.",
                "status_code": response.status_code,
                "url": url
            }

        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        if "text/html" not in content_type.lower():
            return {
                "error": "The URL did not return an HTML webpage.",
                "content_type": content_type
            }

        max_size = 2 * 1024 * 1024
        content_length = response.headers.get("Content-Length")

        if content_length and int(content_length) > max_size:
            return {"error": "Webpage exceeds the 2 MB size limit."}

        chunks = []
        total_size = 0

        for chunk in response.iter_content(chunk_size=8192):
            if not chunk:
                continue

            total_size += len(chunk)

            if total_size > max_size:
                return {"error": "Webpage exceeds the 2 MB size limit."}

            chunks.append(chunk)

        html = b"".join(chunks)
        soup = BeautifulSoup(html, "html.parser")

        for tag in soup([
            "script",
            "style",
            "nav",
            "footer",
            "header",
            "noscript",
            "svg",
            "iframe"
        ]):
            tag.decompose()

        content = soup.get_text(
            separator=" ",
            strip=True
        )

        return {
            "success": True,
            "url": url,
            "title": soup.title.get_text(strip=True) if soup.title else None,
            "content": content[:12000]
        }

    except requests.exceptions.Timeout:
        return {"error": "Website request timed out."}

    except requests.exceptions.RequestException as e:
        return {"error": f"HTTP request failed: {str(e)}"}

    except Exception as e:
        return {"error": f"Web fetch failed: {str(e)}"}

    finally:
        if "response" in locals():
            response.close()


def web_search(query: str, max_results: int = 5):
    """Search the web using multiple DDGS backends."""

    try:
        backends = ["bing", "brave", "google", "duckduckgo"]
        formatted_results = []
        errors = []

        for backend in backends:

            try:
                with DDGS(timeout=20) as ddgs:
                    results = ddgs.text(
                        query=query,
                        max_results=max_results,
                        region="in-en",
                        safesearch="moderate",
                        backend=backend
                    )

                for result in results:

                    raw_url = result.get("href") or result.get("url")

                    if not raw_url:
                        continue

                    parsed = urlparse(raw_url)

                    if parsed.scheme not in ("http", "https"):
                        continue

                    if not parsed.hostname:
                        continue

                    # Avoid duplicate URLs
                    if any(
                        item["url"] == raw_url
                        for item in formatted_results
                    ):
                        continue

                    formatted_results.append({
                        "title": result.get("title"),
                        "url": raw_url,
                        "snippet": result.get("body") or result.get("snippet")
                    })

                    if len(formatted_results) >= max_results:
                        break

                if formatted_results:
                    break

            except Exception as e:
                errors.append(f"{backend}: {str(e)}")

        return {
            "success": bool(formatted_results)  ,
            "query": query,
            "total_results": len(formatted_results),
            "results": formatted_results,
            "error": None if formatted_results else (
                "; ".join(errors) if errors
                else "All search backends returned zero results."
            )
        }

    except Exception as e:
        return {
            "success": False,
            "query": query,
            "total_results": 0,
            "results": [],
            "error": str(e)
        }
