import requests
import logging

logger = logging.getLogger(__name__)

class SecurityScanner:
    def scan_url(self, url: str) -> dict:
        """
        Performs a basic security scan on a given URL.
        Checks for common security headers and provides a simulated vulnerability report.
        """
        results = {
            "url": url,
            "status": "completed",
            "vulnerabilities": [],
            "info": {}
        }

        try:
            response = requests.get(url, timeout=10)
            results["info"]["http_status"] = response.status_code
            results["info"]["response_time_ms"] = response.elapsed.total_seconds() * 1000
            
            headers = response.headers
            results["info"]["headers"] = dict(headers)

            # Basic header checks
            if 'Strict-Transport-Security' not in headers:
                results["vulnerabilities"].append("Missing HSTS header: Potential for MITM attacks.")
            if 'X-Content-Type-Options' not in headers or headers['X-Content-Type-Options'] != 'nosniff':
                results["vulnerabilities"].append("Missing or incorrect X-Content-Type-Options: MIME-sniffing vulnerability.")
            if 'X-Frame-Options' not in headers:
                results["vulnerabilities"].append("Missing X-Frame-Options: Potential for Clickjacking.")
            if 'Content-Security-Policy' not in headers:
                results["vulnerabilities"].append("Missing Content-Security-Policy: Increased risk of XSS attacks.")
            if 'X-XSS-Protection' not in headers or headers['X-XSS-Protection'] != '1; mode=block':
                results["vulnerabilities"].append("Missing or incorrect X-XSS-Protection: XSS attack vulnerability.")
            
            # Simulate more complex checks
            if "admin" in response.text.lower() and "login" in response.text.lower():
                results["vulnerabilities"].append("Potential admin login page detected: Consider restricting access.")
            
            if not results["vulnerabilities"]:
                results["vulnerabilities"].append("No major vulnerabilities detected based on basic checks.")

        except requests.exceptions.Timeout:
            results["status"] = "failed"
            results["vulnerabilities"].append("Scan timed out: The server took too long to respond.")
            logger.error(f"Scan timed out for URL: {url}")
        except requests.exceptions.RequestException as e:
            results["status"] = "failed"
            results["vulnerabilities"].append(f"Network error during scan: {e}")
            logger.error(f"Network error during scan for URL {url}: {e}")
        except Exception as e:
            results["status"] = "failed"
            results["vulnerabilities"].append(f"An unexpected error occurred: {e}")
            logger.error(f"Unexpected error during scan for URL {url}: {e}")
            
        return results

