from datetime import date as datetime_date
from datetime import datetime
from datetime import time as datetime_time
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
