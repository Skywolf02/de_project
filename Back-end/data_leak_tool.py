import requests
import logging

logger = logging.getLogger(__name__)

# It's highly recommended to get an API key from haveibeenpwned.com for production use.
# Without an API key, requests might be rate-limited or blocked.
# For demonstration, we'll use the public API which has strict rate limits.
# API_KEY = os.getenv("HIBP_API_KEY", "") # Example of using environment variable

class DataLeakMonitor:
    def check_email_breach(self, email: str) -> dict:
        """
        Checks if an email address has been compromised in known data breaches
        using the HaveIBeenPwned API.
        """
        url = f"https://haveibeenpwned.com/api/v3/breachedaccount/{email}"
        headers = {
            "User-Agent": "CyberSecurityToolkit-App", # Be polite and identify your app
            "Accept": "application/json"
            # "hibp-api-key": API_KEY # Uncomment and set if you have an API key
        }

        try:
            response = requests.get(url, headers=headers, timeout=10)

            if response.status_code == 200:
                breaches = response.json()
                logger.info(f"Email {email} found in {len(breaches)} breaches.")
                return {"status": "breached", "details": breaches}
            elif response.status_code == 404:
                logger.info(f"Email {email} not found in any known breaches.")
                return {"status": "not_breached", "details": []}
            elif response.status_code == 400:
                logger.warning(f"Bad request for email {email}: {response.text}")
                return {"status": "error", "message": "Bad request (e.g., invalid email format)."}
            elif response.status_code == 403:
                logger.warning(f"Forbidden access to HIBP API. Check API key or rate limits.")
                return {"status": "error", "message": "Access forbidden. Check API key or rate limits."}
            elif response.status_code == 429:
                logger.warning(f"Rate limit exceeded for HIBP API.")
                return {"status": "error", "message": "Rate limit exceeded. Please try again later."}
            else:
                logger.error(f"HIBP API error for {email}: {response.status_code} - {response.text}")
                return {"status": "error", "message": f"HIBP API error: {response.status_code}"}

        except requests.exceptions.RequestException as e:
            logger.error(f"Network error checking email {email} for breaches: {e}")
            return {"status": "error", "message": f"Network error: {e}"}
        except Exception as e:
            logger.error(f"An unexpected error occurred checking email {email}: {e}")
            return {"status": "error", "message": f"An unexpected error occurred: {e}"}

