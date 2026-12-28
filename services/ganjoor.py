import httpx

from config import GANJOOR_API, REQUEST_TIMEOUT


class GanjoorAPI:

    def __init__(self):
        self.base_url = GANJOOR_API.rstrip("/")

    async def get(self, endpoint, params=None):

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            async with httpx.AsyncClient(
                timeout=REQUEST_TIMEOUT,
                follow_redirects=True
            ) as client:

                response = await client.get(
                    url,
                    params=params
                )

                response.raise_for_status()

                return response.json()

        except httpx.TimeoutException:
            return None

        except httpx.HTTPStatusError:
            return None

        except httpx.RequestError:
            return None

        except ValueError:
            return None

    async def get_poets(self):
        return await self.get("poets")

    async def get_poet(self, slug):
        return await self.get(
            "poet",
            params={"url": f"/{slug}"}
        )

    async def get_poem(self, poem_id):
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
        return await self.get(
            f"poem/analysisrhythm/{poem_id}"
        )

    async def analyze_rhyme(self, poem_id):
        return await self.get(
            f"poem/analysisrhyme/{poem_id}"
        )


ganjoor = GanjoorAPI()
