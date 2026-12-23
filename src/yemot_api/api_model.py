import re
from collections.abc import Mapping
from datetime import date as datetime_date
from datetime import datetime
from datetime import time as datetime_time
from enum import StrEnum
from typing import Annotated, Any

from pydantic import BaseModel, Field
from pydantic.functional_validators import BeforeValidator


def _parse_dd_mm_yyyy(v: str) -> datetime_date:
    if isinstance(v, str):
        return datetime.strptime(v, "%d/%m/%Y").date()
    return v


def _empty_str_to_none(v: Any) -> Any:
    if v == "":
        return None
    return v


OptionalInt = Annotated[int | None, BeforeValidator(_empty_str_to_none)]
OptionalStr = Annotated[str | None, BeforeValidator(_empty_str_to_none)]
YemotDateTime = Annotated[datetime, BeforeValidator(_parse_dd_mm_yyyy)]


class ApiModel(BaseModel):
    api_call_id: str | None = Field(default=None, alias="ApiCallId")
    api_phone: str | None = Field(default=None, alias="ApiPhone")
    api_did: str | None = Field(default=None, alias="ApiDID")
    api_real_did: str | None = Field(default=None, alias="ApiRealDID")
    api_extension: str | None = Field(default=None, alias="ApiExtension")
    api_enter_id: str | None = Field(default=None, alias="ApiEnterID")
    api_enter_id_name: str | None = Field(default=None, alias="ApiEnterIDName")
    api_time: str | None = Field(default=None, alias="ApiTime")
    # Campaign the call came from (same as the campaignId returned when starting it); absent on a direct call; off with api_campaign_id_send=no (f2 topic 22705)
    api_campaign_id: OptionalStr = Field(default=None, alias="ApiCampaignId")
    # Sent again after a credit-card charge (credit_card); CreditCard_All per provider, see parse_nedarim_credit_card_all
    credit_card_code: OptionalStr = Field(default=None, alias="CreditCard_CODE")
    credit_card_all: OptionalStr = Field(default=None, alias="CreditCard_All")
    hangup: str | None = Field(default=None)
    api_hangup_extension: str | None = Field(default=None, alias="ApiHangupExtension")
    referred_from: str | None = Field(default=None, alias="ReferredFrom")



class ApiWebhookErrorModel(ApiModel):
    """api_send_webhook_error_link: playing a file from the server answer failed (f2 post 77904)."""

    action: str | None = Field(default=None, alias="Action")
    file_path: str | None = Field(default=None, alias="FilePath")
    status: str | None = Field(default=None, alias="Status")
    message: str | None = Field(default=None, alias="Message")

class QueueModel(BaseModel):
    customer_did: str = Field(alias="CustomerDID")
    real_did: str = Field(alias="RealDID")
    folder: str = Field(alias="Folder")
    phone: str = Field(alias="Phone")
    id_type: str | None = Field(default=None, alias="IdType")
    enter_id: str | None = Field(default=None, alias="EnterId")
    date: YemotDateTime = Field(alias="Date", description="Date in format dd/mm/yyyy")  # https://stackoverflow.com/questions/79788585/how-to-handle-custom-date-format-dd-mm-yyyy-in-query-params-with-inherited-mod
    time: datetime_time = Field(alias="Time")
    hebrew_date: str = Field(alias="HebrewDate")
    module: str = Field(alias="Module")
    queue_status: str = Field(alias="QueueStatus")
    queue_total_seconds: int = Field(alias="QueueTotalSeconds")
    queue_total_time: str = Field(alias="QueueTotalTime")
    queue_waiting_seconds: int = Field(alias="QueueWaitingSeconds")
    queue_waiting_time: str = Field(alias="QueueWaitingTime")
    answer_seconds: int | None = Field(default=None, alias="AnswerSeconds")
    answer_time: str | None = Field(default=None, alias="AnswerTime")
    answer_number: str | None = Field(default=None, alias="AnswerNumber")
    queue_record_path: str | None = Field(default=None, alias="QueueRecordPath")
    yemot_call_id: str | None = Field(default=None, alias="YemotCallID")
    yd_timestamp: int | None = Field(default=None, alias="YDTimestamp")


class QueueSettingsModel(BaseModel):
    api_call_id: str | None = Field(default=None, alias="ApiCallId")
    yemot_call_id: str | None = Field(default=None, alias="YemotCallID")
    api_phone: str | None = Field(default=None, alias="ApiPhone")
    api_did: str | None = Field(default=None, alias="ApiDID")
    api_real_did: str | None = Field(default=None, alias="ApiRealDID")
    api_extension: str | None = Field(default=None, alias="ApiExtension")
    api_enter_id: str | None = Field(default=None, alias="ApiEnterID")
    api_enter_id_name: str | None = Field(default=None, alias="ApiEnterIDName")
    api_time: str | None = Field(default=None, alias="ApiTime")


class RoutingModel(BaseModel):
    customer_did: str = Field(alias="CustomerDID")
    real_did: str = Field(alias="RealDID")
    folder: str = Field(alias="Folder")
    phone: str = Field(alias="Phone")
    id_type: str | None = Field(default=None, alias="IdType")
    enter_id: str | None = Field(default=None, alias="EnterId")
    date: YemotDateTime = Field(alias="Date", description="Date in format dd/mm/yyyy")
    time: datetime_time = Field(alias="Time")
    hebrew_date: str = Field(alias="HebrewDate")
    module: str = Field(alias="Module")
    routing: str = Field(alias="Routing")
    your_id: str = Field(alias="YourID")
    dial_status: str = Field(alias="DialStatus")
    dial_time: OptionalInt = Field(alias="DialTime")
    answer_time: OptionalInt = Field(alias="AnswerTime")
    answer_number: OptionalStr = Field(alias="AnswerNumber")


class NedarimCreditCardAll(BaseModel):
    """``CreditCard_All`` of a nedarim_plus charge: 30 values separated by ``#``, fixed positions, empty = None (f2 post 77904)."""

    status: str | None = None  # 1
    transaction_id: str | None = None  # 2
    last_digits: str | None = None  # 4
    token_id: str | None = None  # 6
    phone: str | None = None  # 9
    amount: str | None = None  # 11
    currency: str | None = None  # 12: 1 = ILS, 2 = USD
    transaction_time: str | None = None  # 13: dd/mm/yyyy HH:MM:SS
    confirmation: str | None = None  # 14
    expiry: str | None = None  # 15: MMYY
    transaction_type: str | None = None  # 16
    payments: str | None = None  # 19
    first_payment: str | None = None  # 20
    mosad_id: str | None = None  # 21
    source: str | None = None  # 26
    mosad_name: str | None = None  # 29
    future_charges_token: str | None = None  # 30
    raw: list[str] = Field(default_factory=list)


_NEDARIM_POSITIONS = {
    "status": 1, "transaction_id": 2, "last_digits": 4, "token_id": 6, "phone": 9, "amount": 11,
    "currency": 12, "transaction_time": 13, "confirmation": 14, "expiry": 15, "transaction_type": 16,
    "payments": 19, "first_payment": 20, "mosad_id": 21, "source": 26, "mosad_name": 29,
    "future_charges_token": 30,
}


def parse_nedarim_credit_card_all(value: str) -> NedarimCreditCardAll:
    parts = value.split("#")

    def at(pos: int) -> str | None:
        return (parts[pos - 1] or None) if pos <= len(parts) else None

    return NedarimCreditCardAll(raw=parts, **{name: at(pos) for name, pos in _NEDARIM_POSITIONS.items()})


class ConfBridgeKeyModel(BaseModel):
    """conf_bridge_send_key_to_url: a listener's key press in a conference room (f2 post 49004).

    GET by default, form POST with api_data_method=POST. No retry on the Yemot side.
    """

    customer_did: str | None = Field(default=None, alias="CustomerDID")
    real_did: str | None = Field(default=None, alias="RealDID")
    folder: str | None = Field(default=None, alias="Folder")
    phone: str | None = Field(default=None, alias="Phone")
    id_type: OptionalStr = Field(default=None, alias="IdType")
    enter_id: OptionalStr = Field(default=None, alias="EnterId")
    val_name: OptionalStr = Field(default=None, alias="ValName")
    school: OptionalStr = Field(default=None, alias="School")
    contact_id: OptionalStr = Field(default=None, alias="ContactID")
    date: str | None = Field(default=None, alias="Date", description="dd/mm/yyyy")
    time: str | None = Field(default=None, alias="Time", description="HH:MM:SS")
    module: str | None = Field(default=None, alias="Module")
    conf_bridge_name: str | None = Field(default=None, alias="ConfBridgeName", description="<system number>-<room extension path>")
    conf_bridge_key: str | None = Field(default=None, alias="ConfBridgeKey")
    conf_bridge_time_key: OptionalInt = Field(default=None, alias="ConfBridgeTimeKey", description="Unix milliseconds")
    yemot_call_id: OptionalStr = Field(default=None, alias="YemotCallID")


class SipDialStatus(StrEnum):
    ANSWER = "ANSWER"
    NOANSWER = "NOANSWER"
    BUSY = "BUSY"
    CANCEL = "CANCEL"
    CHANUNAVAIL = "CHANUNAVAIL"
    CONGESTION = "CONGESTION"


class SipCallEvent(BaseModel):
    event: str | None = None  # start / answer / transfer / end
    time: OptionalInt = None  # Unix milliseconds
    to: OptionalStr = None  # transfer target (event == "transfer")


class SipCallTransfer(BaseModel):
    to: OptionalStr = None
    time: OptionalInt = None
    answered_time: OptionalInt = Field(default=None, alias="answeredTime")
    dial_status: OptionalStr = Field(default=None, alias="dialStatus")
    record_path: OptionalStr = Field(default=None, alias="recordPath")


class SipCallWebhookModel(BaseModel):
    """sip_webhook_url (sip_configuring.ini / sip_out_configuring.ini): data of a SIP account call when it ends (f2 post 60610).

    Form POST; times are Unix milliseconds. Build with :meth:`from_form` — ``history[N][event]`` / ``transfer[to]`` arrive as flat keys.
    ``sip_webhook_add_N`` params arrive in the query string, not in the form.

    Verified live (23/12/2026):

    - Sent ~1s after ``end_time``, once — **no retry** when the server returns an error.
    - ``id`` equals ``SiPanelCallID`` in SipLogs for outgoing calls; incoming log rows carry no id.
    - No extension (``X-Yemot-Path``), dialed DID or ``YemotCallID`` in the payload.
    - A queue call that rings the account: ``record_path`` is ``Trash/QueueRecord/...-Folder-<path>-...``
      (even with ``queue_record=no``); every ring of the queue is a separate webhook with its own id.
    - Internal call: two webhooks (OUT + IN) with different ids; the IN ``source`` is the system number only
      (dialing by extension number sends the caller's extension); the OUT leg is not recorded.
    - Blind transfer: one webhook with ``transfer``; SipLogs has two rows with the same ``SiPanelCallID``.
    """

    id: str | None = None
    account: str | None = None  # e.g. 0773137770=2
    call_type: str | None = Field(default=None, alias="callType")  # IN / OUT
    source: str | None = None
    destination: str | None = None
    start_time: OptionalInt = Field(default=None, alias="startTime")
    answered_time: OptionalInt = Field(default=None, alias="answeredTime")
    end_time: OptionalInt = Field(default=None, alias="endTime")
    status: str | None = None
    dial_status: str | None = Field(default=None, alias="dialStatus")  # ANSWER / NOANSWER / BUSY / CANCEL / CHANUNAVAIL
    has_record: bool | None = Field(default=None, alias="hasRecord")
    # dial_status values: see SipDialStatus (kept as str — Yemot may add values)
    record_path: OptionalStr = Field(default=None, alias="recordPath")
    record_path_account: OptionalStr = Field(default=None, alias="recordPathAccount")
    record_path_remote: OptionalStr = Field(default=None, alias="recordPathRemote")
    history: list[SipCallEvent] = Field(default_factory=list)
    transfer: SipCallTransfer | None = None
    extra: dict[str, str] = Field(default_factory=dict, description="sip_webhook_add_N params and unknown keys")

    @property
    def queue_folder(self) -> str | None:
        """Extension path of the queue that rang the account, from ``record_path`` (``Folder-a.b`` → ``a/b``)."""
        m = re.search(r"QueueRecord/.*?-Folder-(.+?)-DialTo-", self.record_path or "")
        return m.group(1).replace(".", "/") if m else None

    @classmethod
    def from_form(cls, form: Mapping[str, Any]) -> "SipCallWebhookModel":
        known = {name for field in cls.model_fields.values() for name in (field.alias,) if name} | set(cls.model_fields)
        base: dict[str, Any] = {}
        history: dict[int, dict[str, Any]] = {}
        transfer: dict[str, Any] = {}
        extra: dict[str, str] = {}
        for key, value in form.items():
            if m := re.fullmatch(r"history\[(\d+)\]\[(\w+)\]", key):
                history.setdefault(int(m.group(1)), {})[m.group(2)] = value
            elif m := re.fullmatch(r"transfer\[(\w+)\]", key):
                transfer[m.group(1)] = value
            elif key in known and key not in {"history", "transfer", "extra"}:
                base[key] = value
            else:
                extra[key] = str(value)
        if isinstance(base.get("hasRecord"), str):
            base["hasRecord"] = base["hasRecord"].lower() == "true"
        return cls.model_validate({
            **base,
            "history": [history[i] for i in sorted(history)],
            "transfer": transfer or None,
            "extra": extra,
        })
