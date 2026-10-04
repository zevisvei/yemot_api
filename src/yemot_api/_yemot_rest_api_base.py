from __future__ import annotations

import logging
from typing import TYPE_CHECKING, Any

from ._yemot_api_base import YemotBase
from .exceptions import YemotAPIError

if TYPE_CHECKING:
    from collections.abc import MutableMapping

    import httpx
    import requests

    from . import types

logger = logging.getLogger(__name__)

SWITCH_ID_HEADER = "switch-id"
NOT_SUPPORTED_MESSAGE = "{} is not available with an API key, see https://rest.yemot.co.il/start"


class YemotRestBase(YemotBase):
    """Shared logic for the REST API (https://rest.yemot.co.il/start).

    Switch operations keep the names and parameters of the old API and are sent to
    /api/v1/switch/<name> with an API key in the Authorization header and the switch
    uuid (from search_switches) in the switch-id header, instead of a token parameter.
    """

    API_URL = "https://rest.yemot.co.il/api/v1/"
    BASE_URL = f"{API_URL}switch/"
    # the gateway rejects request bodies over 20MB (HTTP 413), the margin is for the multipart headers
    MAX_UPLOAD_SIZE = 20 * 1024 * 1024 - 64 * 1024
    switch_id: str | None

    def __str__(self) -> str:
        return f"{type(self).__name__}(switch_id={self.switch_id!r})"

    def __repr__(self) -> str:
        return self.__str__()

    @property
    def params(self) -> dict:
        return {}

    def _update_headers(self, headers: MutableMapping[str, str]) -> None:
        headers["Authorization"] = f"Bearer {self.token}"
        self._set_switch_id_header(headers, self.switch_id)

    @staticmethod
    def _set_switch_id_header(headers: MutableMapping[str, str], switch_id: str | None) -> None:
        if switch_id:
            headers[SWITCH_ID_HEADER] = switch_id
        else:
            headers.pop(SWITCH_ID_HEADER, None)

    @staticmethod
    def _api_error(json_response: dict, **kwargs: Any) -> YemotAPIError:  # noqa: ANN401
        """Error in the REST format: {"success": false, "error": {"code", "message", "details"}, "coreSso"}."""
        error = json_response.get("error")
        if not isinstance(error, dict):
            error = {"message": error}
        core_sso = json_response.get("coreSso") or {}
        return YemotAPIError(
            "ERROR",
            error.get("code"),
            error.get("message"),
            details=error.get("details"),
            request_id=core_sso.get("requestId"),
            **kwargs
        )

    @staticmethod
    def _check_response(json_response: dict) -> None:
        core_sso = json_response.get("coreSso") or {}
        for warning in core_sso.get("warnings") or []:
            logger.warning("%s (expiresAt=%s)", warning.get("message"), warning.get("expiresAt"))
        if "responseStatus" in json_response:
            YemotBase._check_response(json_response)  # noqa: SLF001
        elif json_response.get("success") is False:
            raise YemotRestBase._api_error(json_response)

    @staticmethod
    def _raise_for_status(response: requests.Response | httpx.Response) -> None:
        """Response hook, raise gateway errors before the response reaches the methods.

        Gateway errors (bad key, permissions, missing switch-id, 429...) come with an HTTP
        error status and the REST error format, the old API errors come with status 200.
        """
        if response.status_code < 400:  # noqa: PLR2004
            return
        kwargs = {"status_code": response.status_code}
        if retry_after := response.headers.get("Retry-After"):
            kwargs["retry_after"] = retry_after
        try:
            json_response = response.json()
        except ValueError:
            raise YemotAPIError("ERROR", response.status_code, response.text, **kwargs) from None  # noqa: EM101
        if isinstance(json_response, dict) and "responseStatus" not in json_response and json_response.get("success") is False:
            raise YemotRestBase._api_error(json_response, **kwargs)

    @staticmethod
    def _normalize_number(number: str) -> str:
        digits = "".join(char for char in number if char.isdigit())
        return f"0{digits[3:]}" if digits.startswith("972") else digits

    @classmethod
    def _find_number(cls, switches: list[types.Switch], number: str) -> types.Switch | None:
        number = cls._normalize_number(number)
        return next((switch for switch in switches if switch.number and cls._normalize_number(switch.number) == number), None)

    @staticmethod
    def _number_not_found(number: str) -> LookupError:
        return LookupError(f"no switch with number {number!r} in the account, or the API key does not allow it")

    def _check_upload_size(self, blob: bytes) -> None:
        """Raise ValueError over the gateway limit, the chunked upload of the old API does not pass the gateway."""
        if len(blob) > self.MAX_UPLOAD_SIZE:
            msg = f"file size {len(blob)} is over the REST API upload limit of {self.MAX_UPLOAD_SIZE} bytes"
            raise ValueError(msg)

    @staticmethod
    def _multipart_params(data: dict[str, Any] | None) -> dict[str, Any]:
        """Return the multipart fields for the query, the gateway breaks text fields in a multipart body."""
        return {k: v for k, v in (data or {}).items() if v is not None}

    def _file_type(self, json_response: dict[str, Any]) -> str | None:
        """Read GetFile response, None when the path does not exist."""
        if json_response.get("responseStatus") == "ERROR" and json_response.get("message") == "file does not exist":
            return None
        self._check_response(json_response)
        return json_response["file"]["fileType"]
