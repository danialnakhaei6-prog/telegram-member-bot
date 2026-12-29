import logging

import httpx

from config import GANJOOR_API, REQUEST_TIMEOUT


logger = logging.getLogger(__name__)


class GanjoorAPI:

    def __init__(self):
        self.base_url = GANJOOR_API.rstrip("/")
        self.client = httpx.AsyncClient(
            timeout=REQUEST_TIMEOUT,
            follow_redirects=True
        )

    async def get(self, endpoint, params=None):

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            response = await self.client.get(
                url,
                params=params
            )

            response.raise_for_status()

            return response.json()

        except httpx.TimeoutException:
            logger.warning("Ganjoor API timeout: %s", endpoint)

        except httpx.HTTPStatusError as error:
            logger.error(
                "Ganjoor API HTTP error: %s - %s",
                endpoint,
                error.response.status_code
            )

        except httpx.RequestError:
            logger.exception(
                "Ganjoor API connection error: %s",
                endpoint
            )

        except ValueError:
            logger.exception(
                "Ganjoor API returned invalid JSON: %s",
                endpoint
            )

        return None

    async def close(self):
        await self.client.aclose()

    async def get_poets(self):
        return await self.get("poets")

    async def get_poet(self, slug):

        if not slug:
            return None

        return await self.get(
            "poet",
            params={"url": f"/{str(slug).strip('/')}"}
        )

    async def get_poem(self, poem_id):

        try:
            poem_id = int(poem_id)
        except (TypeError, ValueError):
            return None

        if poem_id <= 0:
            return None

        return await self.get(
            f"poem/{poem_id}",
            params={
                "verseDetails": "true",
                "catInfo": "true"
            }
        )

    async def search_poems(
        self,
        term,
        page=1,
        page_size=10
    ):

        term = str(term).strip()

        if not term:
            return None

        try:
            page = max(1, int(page))
            page_size = min(100, max(1, int(page_size)))
        except (TypeError, ValueError):
            return None

        return await self.get(
            "poems/search",
            params={
                "term": term,
                "PageNumber": page,
                "PageSize": page_size
            }
        )

    async def random_poem(self):
        return await self.get("poem/random")

    async def hafez_faal(self):
        return await self.get("hafez/faal")

    async def analyze_rhythm(self, poem_id):

        try:
            poem_id = int(poem_id)
        except (TypeError, ValueError):
            return None

        if poem_id <= 0:
            return None

        return await self.get(
            f"poem/analysisrhythm/{poem_id}"
        )

    async def analyze_rhyme(self, poem_id):

        try:
            poem_id = int(poem_id)
        except (TypeError, ValueError):
            return None

        if poem_id <= 0:
            return None

        return await self.get(
            f"poem/analysisrhyme/{poem_id}"
        )


ganjoor = GanjoorAPI()
