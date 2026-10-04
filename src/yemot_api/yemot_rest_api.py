from typing import Any, Self

import requests

from . import types
from ._yemot_rest_api_base import NOT_SUPPORTED_MESSAGE, SWITCH_ID_HEADER, YemotRestBase
from .yemot_api import Yemot

__all__ = [
    "YemotRest"
]


class YemotRest(YemotRestBase, Yemot):
    """Client for https://rest.yemot.co.il/start with a permanent API key.

    All the switch methods of Yemot work the same way, switch_id selects the switch.
    """

    def __init__(
            self,
            api_key: str,
            switch_id: str | None = None
    ) -> None:
        super().__init__(api_key)
        self.switch_id = switch_id

    def _get_session(self) -> requests.Session:
        if self._session is None:
            self._session = requests.Session()
            self._session.hooks["response"].append(self._response_hook)
        self._update_headers(self._session.headers)
        return self._session

    def _response_hook(self, response: requests.Response, *_args: Any, **_kwargs: Any) -> None:  # noqa: ANN401
        self._raise_for_status(response)

    def _post_multipart(self, end_point: str, files: dict[str, Any], data: dict[str, Any] | None = None) -> dict[Any, Any]:
        url = f"{self.BASE_URL}{end_point}"
        client = self._get_session()
        response = client.post(url, params=self._multipart_params(data), files=files)
        json_response = response.json()
        self._check_response(json_response)
        return json_response

    def upload_file(  # noqa: PLR0913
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
        return self._upload_small_file(path, blob, file_name, base_path, convert_audio, auto_numbering=auto_numbering, tts=tts)

    def _api_request(self, method: str, end_point: str, params: dict[str, Any] | None = None, *, switch_id: str | None = None) -> Any:  # noqa: ANN401
        client = self._get_session()
        # a None header value removes the session switch-id, account operations reject it
        response = client.request(method, f"{self.API_URL}{end_point}", params=params, headers={SWITCH_ID_HEADER: switch_id})
        json_response = response.json()
        self._check_response(json_response)
        return json_response["data"]

    def login(self, user_name: str, password: str) -> str:
        raise NotImplementedError(NOT_SUPPORTED_MESSAGE.format("Login"))

    def logout(self) -> bool:
        raise NotImplementedError(NOT_SUPPORTED_MESSAGE.format("Logout"))

    def _get_file_type(self, what: str) -> str | None:
        client = self._get_session()
        response = client.get(f"{self.BASE_URL}GetFile", params={"what": what}).json()
        return self._file_type(response)

    def check_if_file_exists(self, path: str, base_path: str = "ivr2:/") -> bool:
        """CheckIfFileExists is not available in the REST API, checked with GetFile."""
        file_type = self._get_file_type(f"{base_path}{path}")
        return file_type is not None and file_type != "EXT"

    def check_if_folder_exists(self, path: str | int, base_path: str = "ivr2:/") -> bool:
        """CheckIfFolderExists is not available in the REST API, checked with GetFile."""
        return self._get_file_type(f"{base_path}{path}") == "EXT"

    def get_profile(self) -> types.Profile:
        response = self._api_request("GET", "usersApi/profile")
        return types.Profile(**response)

    def get_security(self) -> types.Security:
        response = self._api_request("GET", "usersApi/security")
        return types.Security(**response)

    def get_api_key(self) -> types.ApiKey:
        response = self._api_request("GET", "apiKeys/self")
        return types.ApiKey(**response)

    def revoke_api_key(self) -> bool:
        """Permanently revokes the API key of this client."""
        response = self._api_request("DELETE", "apiKeys/self")
        return response["revoked"]

    def search_switches(self, limit: int | None = None, after: str | None = None) -> types.SwitchesSearch:
        """Pass the returned next as after to get the next page."""
        params = self._filter_params(other_params={"limit": limit, "after": after})
        response = self._api_request("GET", "switches/search", params)
        return types.SwitchesSearch(**response)

    def get_switch(self, switch_id: str | None = None) -> types.Switch:
        response = self._api_request("GET", "switches/get", switch_id=switch_id or self.switch_id)
        return types.Switch(**response)

    def find_switch(self, number: str) -> types.Switch | None:
        """Find a switch of the account by its phone number (0791234567 or +972791234567)."""
        after = None
        while True:
            page = self.search_switches(limit=100, after=after)
            if switch := self._find_number(page.items, number):
                return switch
            if page.next is None:
                return None
            after = page.next

    @classmethod
    def from_number(cls, api_key: str, number: str) -> Self:
        """Create a client for the switch with this phone number, LookupError when it is not in the account."""
        yemot = cls(api_key)
        try:
            switch = yemot.find_switch(number)
        except BaseException:
            yemot.close()
            raise
        if switch is None:
            yemot.close()
            raise cls._number_not_found(number)
        yemot.switch_id = switch.uuid
        return yemot
