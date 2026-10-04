from typing import Any, Self

import httpx

from . import types
from ._yemot_rest_api_base import NOT_SUPPORTED_MESSAGE, YemotRestBase
from .async_yemot_api import AsyncYemot

__all__ = [
    "AsyncYemotRest"
]


class AsyncYemotRest(YemotRestBase, AsyncYemot):
    """Async client for https://rest.yemot.co.il/start with a permanent API key.

    All the switch methods of AsyncYemot work the same way, switch_id selects the switch.
    """

    def __init__(
            self,
            api_key: str,
            switch_id: str | None = None,
            timeout: httpx.Timeout | None = None
    ) -> None:
        super().__init__(api_key, timeout)
        self.switch_id = switch_id

    def _get_session(self) -> httpx.AsyncClient:
        if self._session is None:
            self._session = httpx.AsyncClient(timeout=self._timeout, event_hooks={"response": [self._response_hook]})
        self._update_headers(self._session.headers)
        return self._session

    async def _response_hook(self, response: httpx.Response) -> None:
        if response.status_code >= 400:  # noqa: PLR2004
            await response.aread()
        self._raise_for_status(response)

    async def _post_multipart(self, end_point: str, files: dict[str, Any], data: dict[str, Any] | None = None) -> dict[Any, Any]:
        url = f"{self.BASE_URL}{end_point}"
        client = self._get_session()
        response = await client.post(url, params=self._multipart_params(data), files=files)
        json_response = response.json()
        self._check_response(json_response)
        return json_response

    async def upload_file(  # noqa: PLR0913
        self,
        path: str,
        blob: bytes,
        file_name: str,
        base_path: str = "ivr2:",
        convert_audio: bool | None = None,  # noqa: FBT001
        auto_numbering: bool | None = None,  # noqa: FBT001
        tts: bool | None = None  # noqa: FBT001
    ) -> types.UploadFile:
        """Single request upload, up to MAX_UPLOAD_SIZE (path is the full file path)."""
        self._check_upload_size(blob)
        return await self._upload_small_file(path, blob, file_name, base_path, convert_audio, auto_numbering=auto_numbering, tts=tts)

    async def _api_request(self, method: str, end_point: str, params: dict[str, Any] | None = None, *, switch_id: str | None = None) -> Any:  # noqa: ANN401
        client = self._get_session()
        request = client.build_request(method, f"{self.API_URL}{end_point}", params=params)
        # account operations reject a switch-id header
        self._set_switch_id_header(request.headers, switch_id)
        response = await client.send(request)
        json_response = response.json()
        self._check_response(json_response)
        return json_response["data"]

    async def login(self, user_name: str, password: str) -> str:
        raise NotImplementedError(NOT_SUPPORTED_MESSAGE.format("Login"))

    async def logout(self) -> bool:
        raise NotImplementedError(NOT_SUPPORTED_MESSAGE.format("Logout"))

    async def _get_file_type(self, what: str) -> str | None:
        client = self._get_session()
        response = (await client.get(f"{self.BASE_URL}GetFile", params={"what": what})).json()
        return self._file_type(response)

    async def check_if_file_exists(self, path: str, base_path: str = "ivr2:/") -> bool:
        """CheckIfFileExists is not available in the REST API, checked with GetFile."""
        file_type = await self._get_file_type(f"{base_path}{path}")
        return file_type is not None and file_type != "EXT"

    async def check_if_folder_exists(self, path: str | int, base_path: str = "ivr2:/") -> bool:
        """CheckIfFolderExists is not available in the REST API, checked with GetFile."""
        return await self._get_file_type(f"{base_path}{path}") == "EXT"

    async def get_profile(self) -> types.Profile:
        response = await self._api_request("GET", "usersApi/profile")
        return types.Profile(**response)

    async def get_security(self) -> types.Security:
        response = await self._api_request("GET", "usersApi/security")
        return types.Security(**response)

    async def get_api_key(self) -> types.ApiKey:
        response = await self._api_request("GET", "apiKeys/self")
        return types.ApiKey(**response)

    async def revoke_api_key(self) -> bool:
        """Permanently revokes the API key of this client."""
        response = await self._api_request("DELETE", "apiKeys/self")
        return response["revoked"]

    async def search_switches(self, limit: int | None = None, after: str | None = None) -> types.SwitchesSearch:
        """Pass the returned next as after to get the next page."""
        params = self._filter_params(other_params={"limit": limit, "after": after})
        response = await self._api_request("GET", "switches/search", params)
        return types.SwitchesSearch(**response)

    async def get_switch(self, switch_id: str | None = None) -> types.Switch:
        response = await self._api_request("GET", "switches/get", switch_id=switch_id or self.switch_id)
        return types.Switch(**response)

    async def find_switch(self, number: str) -> types.Switch | None:
        """Find a switch of the account by its phone number (0791234567 or +972791234567)."""
        after = None
        while True:
            page = await self.search_switches(limit=100, after=after)
            if switch := self._find_number(page.items, number):
                return switch
            if page.next is None:
                return None
            after = page.next

    @classmethod
    async def from_number(cls, api_key: str, number: str, timeout: httpx.Timeout | None = None) -> Self:  # noqa: ASYNC109
        """Create a client for the switch with this phone number, LookupError when it is not in the account."""
        yemot = cls(api_key, timeout=timeout)
        try:
            switch = await yemot.find_switch(number)
        except BaseException:
            await yemot.close()
            raise
        if switch is None:
            await yemot.close()
            raise cls._number_not_found(number)
        yemot.switch_id = switch.uuid
        return yemot
