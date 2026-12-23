import json
import inspect
import pytest
import datetime

from android_sms_gateway.enums import (
    DeviceState,
    WebhookEvent,
    MessagePriority,
    WebhookDelivery,
)
from android_sms_gateway.domain import (
    Device,
    MessageState,
    RecipientState,
    Webhook,
    Message,
    TextMessage,
    DataMessage,
    MmsAttachment,
    MmsMessage,
    InboxRefreshRequest,
)


# Test for successful instantiation from a dictionary
def test_message_state_from_dict():
    payload = {
        "id": "123",
        "state": "Pending",
        "recipients": [
            {"phoneNumber": "123", "state": "Pending"},
            {"phoneNumber": "456", "state": "Pending"},
        ],
        "isHashed": True,
        "isEncrypted": False,
    }

    message_state = MessageState.from_dict(payload)
    assert message_state.id == payload["id"]
    assert message_state.state.name == payload["state"]
    assert all(
        isinstance(recipient, RecipientState) for recipient in message_state.recipients
    )
    assert len(message_state.recipients) == len(payload["recipients"])
    assert message_state.is_hashed == payload["isHashed"]
    assert message_state.is_encrypted == payload["isEncrypted"]


# Test for backward compatibility
def test_message_state_from_dict_backwards_compatibility():
    payload = {
        "id": "123",
        "state": "Pending",
        "recipients": [
            {"phoneNumber": "123", "state": "Pending"},
            {"phoneNumber": "456", "state": "Pending"},
        ],
    }

    message_state = MessageState.from_dict(payload)
    assert message_state.id == payload["id"]
    assert message_state.state.name == payload["state"]
    assert all(
        isinstance(recipient, RecipientState) for recipient in message_state.recipients
    )
    assert len(message_state.recipients) == len(payload["recipients"])
    assert message_state.is_hashed is False
    assert message_state.is_encrypted is False


# Test for handling missing fields
def test_message_state_from_dict_missing_fields():
    incomplete_payload = {
        "id": "123",
        # 'state' is missing
        "recipients": [
            {"phoneNumber": "123", "state": "Pending"}
        ],  # Assume one recipient is enough to test
        "isHashed": True,
        "isEncrypted": False,
    }

    with pytest.raises(KeyError):
        MessageState.from_dict(incomplete_payload)


# Test for handling incorrect types
def test_message_state_from_dict_incorrect_types():
    incorrect_payload = {
        "id": 123,  # Should be a string
        "state": 42,  # Should be a string that can be converted to a ProcessState
        "recipients": "Alice, Bob",  # Should be a list of dictionaries
        "isHashed": "yes",  # Should be a boolean
        "isEncrypted": "no",  # Should be a boolean
    }

    with pytest.raises(
        Exception
    ):  # Replace Exception with the specific exception you expect
        MessageState.from_dict(incorrect_payload)


def test_message_state_from_dict_with_created_at():
    payload = {
        "id": "123",
        "state": "Pending",
        "recipients": [{"phoneNumber": "123", "state": "Pending"}],
        "isHashed": True,
        "isEncrypted": False,
        "createdAt": "2026-08-23T10:30:15Z",
    }

    message_state = MessageState.from_dict(payload)

    assert isinstance(message_state.created_at, datetime.datetime)
    assert message_state.created_at == datetime.datetime.fromisoformat(
        "2026-08-23T10:30:15+00:00"
    )


def test_message_state_created_at_defaults_to_none_when_absent():
    payload = {
        "id": "123",
        "state": "Pending",
        "recipients": [{"phoneNumber": "123", "state": "Pending"}],
    }

    message_state = MessageState.from_dict(payload)

    assert message_state.created_at is None


def test_message_state_created_at_none_value():
    payload = {
        "id": "123",
        "state": "Pending",
        "recipients": [{"phoneNumber": "123", "state": "Pending"}],
        "createdAt": None,
    }

    message_state = MessageState.from_dict(payload)

    assert message_state.created_at is None


def test_message_state_created_at_malformed_does_not_crash():
    payload = {
        "id": "123",
        "state": "Pending",
        "recipients": [{"phoneNumber": "123", "state": "Pending"}],
        "createdAt": "not-a-valid-timestamp",
    }

    message_state = MessageState.from_dict(payload)

    assert message_state.created_at is None


def test_device_from_dict_with_public_key():
    payload = {
        "id": "device-1",
        "name": "ZTE/BLADE",
        "publicKey": "MIIBIjANBgkqhkiG9w0BAQEFAASC",
        "keyVersion": 2,
    }

    device = Device.from_dict(payload)

    assert device.public_key == payload["publicKey"]
    assert device.key_version == payload["keyVersion"]


def test_device_from_dict_without_public_key():
    device = Device.from_dict({"id": "device-1", "name": "ZTE/BLADE"})

    assert device.public_key is None
    assert device.key_version is None


def test_device_from_dict_with_state():
    assert Device.from_dict({"id": "device-1", "name": "ZTE/BLADE", "state": "Disabled"}).state == DeviceState.DISABLED
    assert Device.from_dict({"id": "device-1", "name": "ZTE/BLADE", "state": "Active"}).state == DeviceState.ACTIVE


def test_device_from_dict_without_state():
    device = Device.from_dict({"id": "device-1", "name": "ZTE/BLADE"})

    assert device.state is None


def test_webhook_from_dict():
    """
    Tests that a Webhook instance can be successfully instantiated from a dictionary
    representation of a webhook.
    """
    payload = {
        "id": "webhook_123",
        "url": "https://example.com/webhook",
        "event": "sms:received",
    }

    webhook = Webhook.from_dict(payload)

    assert webhook.id == payload["id"]
    assert webhook.url == payload["url"]
    assert webhook.event == WebhookEvent(payload["event"])


def test_webhook_asdict():
    """
    Tests that a Webhook instance can be successfully converted to a dictionary
    representation and that the fields match the expected values.

    This test ensures that the asdict method of the Webhook class returns a dictionary
    with the correct keys and values.
    """
    webhook = Webhook(
        id="webhook_123",
        url="https://example.com/webhook",
        event=WebhookEvent.SMS_RECEIVED,
    )

    expected_dict = {
        "id": "webhook_123",
        "url": "https://example.com/webhook",
        "event": "sms:received",
    }

    assert webhook.asdict() == expected_dict

    webhook = Webhook(
        id=None,
        url="https://example.com/webhook",
        event=WebhookEvent.SMS_RECEIVED,
    )

    expected_dict = {
        "id": None,
        "url": "https://example.com/webhook",
        "event": "sms:received",
    }

    assert webhook.asdict() == expected_dict


def test_webhook_event_message_and_legacy_values_byte_exact():
    """
    Pins the canonical message:* webhook event names byte-exact alongside
    their retained legacy sms:* counterparts (client-go domain_webhooks.go).
    """
    assert WebhookEvent.MESSAGE_SENT.value == "message:sent"
    assert WebhookEvent.MESSAGE_DELIVERED.value == "message:delivered"
    assert WebhookEvent.MESSAGE_FAILED.value == "message:failed"
    assert WebhookEvent.MESSAGE_CANCELLED.value == "message:cancelled"

    assert WebhookEvent.SMS_SENT.value == "sms:sent"
    assert WebhookEvent.SMS_DELIVERED.value == "sms:delivered"
    assert WebhookEvent.SMS_FAILED.value == "sms:failed"
    assert WebhookEvent.SMS_CANCELLED.value == "sms:cancelled"

    # Round-trip: raw wire string -> enum -> wire string is byte-exact.
    for raw in (
        "message:sent",
        "message:delivered",
        "message:failed",
        "message:cancelled",
        "sms:sent",
        "sms:delivered",
        "sms:failed",
        "sms:cancelled",
    ):
        assert WebhookEvent(raw).value == raw

    # Legacy and new names remain distinct enum members.
    assert WebhookEvent.SMS_SENT is not WebhookEvent.MESSAGE_SENT
    assert WebhookEvent.SMS_DELIVERED is not WebhookEvent.MESSAGE_DELIVERED
    assert WebhookEvent.SMS_FAILED is not WebhookEvent.MESSAGE_FAILED
    assert WebhookEvent.SMS_CANCELLED is not WebhookEvent.MESSAGE_CANCELLED


def test_webhook_from_dict_with_message_event():
    """
    Webhook.from_dict accepts a message:* event string and asdict echoes
    the raw name back byte-exact.
    """
    webhook = Webhook.from_dict(
        {
            "id": "webhook_1",
            "url": "https://example.com/webhook",
            "event": "message:sent",
        }
    )

    assert webhook.event is WebhookEvent.MESSAGE_SENT
    assert webhook.asdict()["event"] == "message:sent"


def test_legacy_outgoing_members_carry_deprecated_docstrings():
    """
    The 4 legacy outgoing members keep their values and each docstring
    names its MESSAGE_* replacement (client-go Deprecated markers).
    """
    source = inspect.getsource(WebhookEvent)
    for member, replacement in (
        ("SMS_SENT", "MESSAGE_SENT"),
        ("SMS_DELIVERED", "MESSAGE_DELIVERED"),
        ("SMS_FAILED", "MESSAGE_FAILED"),
        ("SMS_CANCELLED", "MESSAGE_CANCELLED"),
    ):
        start = source.index(member + " = ")
        end = source.index('"""', start)
        block = source[start:source.index('"""', end + 3)]
        assert "Deprecated: Use {} instead.".format(replacement) in block

    assert WebhookEvent.SMS_SENT.value == "sms:sent"
    assert WebhookEvent.SMS_DELIVERED.value == "sms:delivered"
    assert WebhookEvent.SMS_FAILED.value == "sms:failed"
    assert WebhookEvent.SMS_CANCELLED.value == "sms:cancelled"


@pytest.mark.parametrize(
    "message_content,phone_numbers,with_delivery_report,is_encrypted,id,ttl,sim_number,priority,expected",
    [
        (
            "Hello, world!",
            ["123", "456"],
            True,
            False,
            "msg_123",
            300,
            1,
            MessagePriority.BYPASS_THRESHOLD,
            {
                "textMessage": {"text": "Hello, world!"},
                "phoneNumbers": ["123", "456"],
                "withDeliveryReport": True,
                "isEncrypted": False,
                "id": "msg_123",
                "ttl": 300,
                "simNumber": 1,
                "priority": 100,
            },
        ),
        (
            "Hello, world!",
            ["123", "456"],
            True,
            False,
            None,
            None,
            None,
            None,
            {
                "textMessage": {"text": "Hello, world!"},
                "phoneNumbers": ["123", "456"],
                "withDeliveryReport": True,
                "isEncrypted": False,
                "priority": 0,
            },
        ),
        (
            "Hello, world!",
            ["123", "456"],
            True,
            False,
            "msg_123",
            None,
            1,
            None,
            {
                "textMessage": {"text": "Hello, world!"},
                "phoneNumbers": ["123", "456"],
                "withDeliveryReport": True,
                "isEncrypted": False,
                "id": "msg_123",
                "simNumber": 1,
                "priority": 0,
            },
        ),
        (
            "Hello, world!",
            ["123", "456"],
            True,
            False,
            "msg_123",
            None,
            None,
            MessagePriority.DEFAULT,
            {
                "textMessage": {"text": "Hello, world!"},
                "phoneNumbers": ["123", "456"],
                "withDeliveryReport": True,
                "isEncrypted": False,
                "id": "msg_123",
                "priority": 0,
            },
        ),
        (
            "Hi",
            ["555"],
            True,
            False,
            None,
            None,
            None,
            MessagePriority.MINIMUM,
            {
                "textMessage": {"text": "Hi"},
                "phoneNumbers": ["555"],
                "withDeliveryReport": True,
                "isEncrypted": False,
                "priority": -128,
            },
        ),
    ],
)
def test_message_asdict(
    message_content,
    phone_numbers,
    with_delivery_report,
    is_encrypted,
    id,
    ttl,
    sim_number,
    priority,
    expected,
):
    """
    Tests that a Message instance can be successfully converted to a dictionary
    representation with camelCase keys; non-None fields are included and
    priority is always emitted (0 when unset, mirroring Go wire parity).
    Uses parametrized testing to cover multiple scenarios.
    """
    message = Message(
        text_message=TextMessage(text=message_content),
        phone_numbers=phone_numbers,
        with_delivery_report=with_delivery_report,
        is_encrypted=is_encrypted,
        id=id,
        ttl=ttl,
        sim_number=sim_number,
        priority=priority,
    )

    assert message.asdict() == expected


# Test for Message with data_message instead of text_message
def test_message_with_data_message_only():
    """Test creating a message with data_message only"""
    data_msg = DataMessage(data="base64encodeddata", port=1234)
    message = Message(
        phone_numbers=["123", "456"],
        data_message=data_msg,
        with_delivery_report=True,
        is_encrypted=False,
    )

    assert message.data_message == data_msg
    assert message.text_message is None


def test_message_serialization_with_data_message():
    """Test serialization includes data_message"""
    data_msg = DataMessage(data="base64encodeddata", port=1234)
    message = Message(
        phone_numbers=["123", "456"],
        data_message=data_msg,
        with_delivery_report=True,
        is_encrypted=False,
        id="msg_123",
        device_id="device_001",
    )

    expected_dict = {
        "dataMessage": {"data": "base64encodeddata", "port": 1234},
        "phoneNumbers": ["123", "456"],
        "withDeliveryReport": True,
        "isEncrypted": False,
        "id": "msg_123",
        "deviceId": "device_001",
        "priority": 0,
    }

    assert message.asdict() == expected_dict


# Test for Message with both ttl and valid_until (should raise ValueError)
def test_message_with_both_ttl_and_valid_until_raises_error():
    """Test that providing both ttl and valid_until raises ValueError"""
    text_msg = TextMessage(text="Hello, world!")

    with pytest.raises(ValueError, match="ttl and valid_until are mutually exclusive"):
        Message(
            phone_numbers=["123", "456"],
            text_message=text_msg,
            ttl=300,
            valid_until=datetime.datetime.now() + datetime.timedelta(seconds=600),
        )


def test_message_with_ttl_only():
    """Test that providing only ttl works correctly"""
    text_msg = TextMessage(text="Hello, world!")
    message = Message(
        phone_numbers=["123", "456"],
        text_message=text_msg,
        ttl=300,
    )

    assert message.ttl == 300
    assert message.valid_until is None
    assert "ttl" in message.asdict()
    assert "validUntil" not in message.asdict()


def test_message_with_valid_until_only():
    """Test that providing only valid_until works correctly"""
    text_msg = TextMessage(text="Hello, world!")
    valid_until_time = datetime.datetime.now() + datetime.timedelta(seconds=600)
    message = Message(
        phone_numbers=["123", "456"],
        text_message=text_msg,
        valid_until=valid_until_time,
    )

    assert message.valid_until == valid_until_time
    assert message.ttl is None
    assert "validUntil" in message.asdict()
    assert "ttl" not in message.asdict()


# Test content property for both text and data messages, plus error case
def test_message_content_property_with_text_message():
    """Test content property returns text_message when text is set"""
    text_msg = TextMessage(text="Hello, world!")
    message = Message(
        phone_numbers=["123", "456"],
        text_message=text_msg,
    )

    assert message.content == "Hello, world!"


def test_message_content_property_with_data_message():
    """Test content property returns data_message when data is set"""
    data_msg = DataMessage(data="base64encodeddata", port=1234)
    message = Message(
        phone_numbers=["123", "456"],
        data_message=data_msg,
    )

    assert message.content == "base64encodeddata"


def test_message_without_text_or_data_raises_error():
    """Test that creating message without text or data raises appropriate error"""
    message = Message(phone_numbers=["123", "456"])

    with pytest.raises(ValueError, match="Message has no content"):
        _ = message.content


def test_message_content_property_with_mms_message():
    """Test content property returns mms text when mms_message has text"""
    mms_msg = MmsMessage(text="World")
    message = Message(
        phone_numbers=["123", "456"],
        mms_message=mms_msg,
    )

    assert message.content == "World"


def test_message_content_property_with_mms_message_without_text_raises_error():
    """Test content property raises when mms_message has no text"""
    mms_msg = MmsMessage(subject="Hello")
    message = Message(
        phone_numbers=["123", "456"],
        mms_message=mms_msg,
    )

    with pytest.raises(ValueError, match="Message has no content"):
        _ = message.content


def test_message_content_prefers_text_over_mms():
    """Test content property returns text_message over mms_message."""
    message = Message(
        phone_numbers=["123", "456"],
        text_message=TextMessage(text="Hello"),
        mms_message=MmsMessage(text="World"),
    )

    assert message.content == "Hello"


# Test serialization including device_id and valid_until
def test_message_serialization_with_device_id():
    """Test serialization includes device_id when present"""
    text_msg = TextMessage(text="Hello, world!")
    message = Message(
        phone_numbers=["123", "456"],
        text_message=text_msg,
        device_id="device_001",
    )

    assert "deviceId" in message.asdict()
    assert message.asdict()["deviceId"] == "device_001"


def test_message_serialization_with_valid_until():
    """Test serialization includes valid_until when present"""
    text_msg = TextMessage(text="Hello, world!")
    valid_until_time = datetime.datetime.now() + datetime.timedelta(seconds=600)
    message = Message(
        phone_numbers=["123", "456"],
        text_message=text_msg,
        valid_until=valid_until_time,
    )

    assert "validUntil" in message.asdict()
    assert message.asdict()["validUntil"] == valid_until_time.isoformat()


def test_message_serialization_with_ttl():
    """Test serialization includes ttl when present"""
    text_msg = TextMessage(text="Hello, world!")
    message = Message(
        phone_numbers=["123", "456"],
        text_message=text_msg,
        ttl=300,
    )

    assert "ttl" in message.asdict()
    assert message.asdict()["ttl"] == 300


def test_message_serialization_format_for_text_message():
    """Test serialization format for text message"""
    text_msg = TextMessage(text="Hello, world!")
    message = Message(
        phone_numbers=["123", "456"],
        text_message=text_msg,
        with_delivery_report=True,
        is_encrypted=False,
        id="msg_123",
        device_id="device_001",
        ttl=300,
        sim_number=1,
        priority=MessagePriority.BYPASS_THRESHOLD,
    )

    expected_dict = {
        "textMessage": {"text": "Hello, world!"},
        "phoneNumbers": ["123", "456"],
        "withDeliveryReport": True,
        "isEncrypted": False,
        "id": "msg_123",
        "deviceId": "device_001",
        "ttl": 300,
        "simNumber": 1,
        "priority": 100,
    }

    assert message.asdict() == expected_dict


def test_message_serialization_format_for_data_message():
    """Test serialization format for data message"""
    data_msg = DataMessage(data="base64encodeddata", port=1234)
    message = Message(
        phone_numbers=["123", "456"],
        data_message=data_msg,
        with_delivery_report=True,
        is_encrypted=False,
        id="msg_123",
        device_id="device_001",
        ttl=300,
        sim_number=1,
        priority=MessagePriority.BYPASS_THRESHOLD,
    )

    expected_dict = {
        "dataMessage": {"data": "base64encodeddata", "port": 1234},
        "phoneNumbers": ["123", "456"],
        "withDeliveryReport": True,
        "isEncrypted": False,
        "id": "msg_123",
        "deviceId": "device_001",
        "ttl": 300,
        "simNumber": 1,
        "priority": 100,
    }

    assert message.asdict() == expected_dict


# Inbox refresh request


def test_inbox_refresh_request_asdict_includes_device_id():
    """
    Tests that InboxRefreshRequest.asdict includes deviceId when device_id
    is set, along with ISO-8601 since/until values.
    """
    since = datetime.datetime(2026, 8, 1, 10, 0, 0)
    until = datetime.datetime(2026, 8, 2, 10, 0, 0)
    request = InboxRefreshRequest(
        since=since,
        until=until,
        device_id="device_1",
    )

    result = request.asdict()

    assert result["deviceId"] == "device_1"
    assert result["since"] == "2026-08-01T10:00:00"
    assert result["until"] == "2026-08-02T10:00:00"


def test_inbox_refresh_request_asdict_omits_device_id_when_none():
    """
    Tests that InboxRefreshRequest.asdict omits deviceId when device_id
    is None.
    """
    request = InboxRefreshRequest(
        since=datetime.datetime(2026, 8, 1),
        until=datetime.datetime(2026, 8, 2),
        device_id=None,
    )

    assert "deviceId" not in request.asdict()


def test_inbox_refresh_request_asdict_since_until_iso_8601():
    """
    Tests that since/until serialize to ISO-8601 strings in
    InboxRefreshRequest.asdict.
    """
    since = datetime.datetime(2026, 8, 1, 10, 30, 15)
    until = since + datetime.timedelta(hours=2)

    result = InboxRefreshRequest(since=since, until=until).asdict()

    assert result["since"] == since.isoformat()
    assert result["until"] == until.isoformat()
    assert isinstance(result["since"], str)
    assert isinstance(result["until"], str)


def test_inbox_refresh_request_asdict_optional_fields():
    """
    Tests that InboxRefreshRequest.asdict includes messageTypes,
    triggerWebhooks and webhookDelivery when set, and omits them when None.
    """
    since = datetime.datetime(2026, 8, 1)
    until = datetime.datetime(2026, 8, 2)

    full = InboxRefreshRequest(
        since=since,
        until=until,
        message_types=["SMS", "DATA_SMS", "MMS", "MMS_DOWNLOADED"],
        webhook_delivery=WebhookDelivery.BATCH,
    )
    result = full.asdict()
    assert result["messageTypes"] == ["SMS", "DATA_SMS", "MMS", "MMS_DOWNLOADED"]
    assert result["webhookDelivery"] == "Batch"

    minimal = InboxRefreshRequest(since=since, until=until)
    result = minimal.asdict()
    assert "messageTypes" not in result
    assert "webhookDelivery" not in result


def test_mms_payload_types_importable_from_domain():
    """
    Regression test: MMS webhook payload types must remain importable from
    android_sms_gateway.domain (defined in .webhooks but re-exported for
    backward compatibility with master).
    """
    import android_sms_gateway
    import android_sms_gateway.domain as domain
    from android_sms_gateway import webhooks

    for name in ("MmsReceivedPayload", "MmsDownloadedPayload", "MmsDownloadedAttachment"):
        assert hasattr(domain, name), f"android_sms_gateway.domain.{name} is missing"
        assert hasattr(android_sms_gateway, name), f"android_sms_gateway.{name} is missing"
        assert getattr(domain, name) is getattr(webhooks, name)


# MMS message serialization


def _locked_mms_message() -> MmsMessage:
    """Builds the shared locked-fixture MmsMessage."""
    return MmsMessage(
        subject="Hello",
        text="World",
        attachments=[
            MmsAttachment(
                content_type="image/png",
                name="picture.png",
                data="BASE64DATA",
            )
        ],
    )


def test_mms_attachment_asdict_omits_none_name():
    """MmsAttachment.asdict emits contentType and data, omits name when None."""
    attachment = MmsAttachment(content_type="image/png", data="BASE64DATA")

    assert attachment.asdict() == {
        "contentType": "image/png",
        "data": "BASE64DATA",
    }


def test_mms_attachment_asdict_includes_name_when_set():
    """MmsAttachment.asdict includes name when set (Go omitempty pointer parity)."""
    attachment = MmsAttachment(
        content_type="image/png",
        name="picture.png",
        data="BASE64DATA",
    )

    assert attachment.asdict() == {
        "contentType": "image/png",
        "name": "picture.png",
        "data": "BASE64DATA",
    }


def test_mms_message_asdict_omits_none_fields():
    """MmsMessage.asdict emits only explicit non-None fields."""
    assert MmsMessage().asdict() == {}
    assert MmsMessage(text="World").asdict() == {"text": "World"}
    assert MmsMessage(subject="Hello").asdict() == {"subject": "Hello"}


def test_mms_message_asdict_omits_empty_attachments():
    """MmsMessage.asdict omits attachments when None or empty (Go omitempty parity)."""
    assert "attachments" not in MmsMessage(text="World").asdict()
    assert "attachments" not in MmsMessage(text="World", attachments=[]).asdict()


def test_mms_message_asdict_emits_attachments_when_present():
    """MmsMessage.asdict emits attachments when non-empty."""
    mms = _locked_mms_message()

    assert mms.asdict() == {
        "subject": "Hello",
        "text": "World",
        "attachments": [
            {
                "contentType": "image/png",
                "name": "picture.png",
                "data": "BASE64DATA",
            }
        ],
    }


def test_mms_message_serialization_matches_locked_fixture_byte_for_byte():
    """MmsMessage serializes byte-for-byte to the shared locked wire fixture."""
    mms = _locked_mms_message()

    actual = json.dumps(mms.asdict(), separators=(",", ":"))

    assert actual == (
        '{"subject":"Hello","text":"World","attachments":'
        '[{"contentType":"image/png","name":"picture.png","data":"BASE64DATA"}]}'
    )


def test_message_asdict_with_mms_message_matches_locked_fixture_byte_for_byte():
    """Full Message envelope serializes mmsMessage verbatim (Go omitempty parity)."""
    message = Message(
        phone_numbers=["79990001234"],
        mms_message=_locked_mms_message(),
    )

    actual = json.dumps(message.asdict(), separators=(",", ":"))

    assert actual == (
        '{"phoneNumbers":["79990001234"],'
        '"mmsMessage":{"subject":"Hello","text":"World","attachments":'
        '[{"contentType":"image/png","name":"picture.png","data":"BASE64DATA"}]},'
        '"withDeliveryReport":true,"isEncrypted":false,"priority":0}'
    )


def test_message_asdict_omits_mms_message_when_unset():
    """Message.asdict omits mmsMessage entirely when None."""
    message = Message(
        phone_numbers=["123"],
        text_message=TextMessage(text="hi"),
    )

    assert "mmsMessage" not in message.asdict()


def test_message_asdict_mms_message_omits_empty_attachments():
    """Message envelope with MMS text-only payload omits attachments."""
    message = Message(
        phone_numbers=["123"],
        mms_message=MmsMessage(text="World"),
    )

    mms = message.asdict()["mmsMessage"]
    assert mms == {"text": "World"}
    assert "attachments" not in mms


def test_message_asdict_mms_message_partial_fields():
    """Only explicit MMS fields are emitted; None subject/text/name stay absent."""
    message = Message(
        phone_numbers=["123"],
        mms_message=MmsMessage(
            subject="Hello",
            attachments=[
                MmsAttachment(content_type="image/png", data="BASE64DATA"),
            ],
        ),
    )

    mms = message.asdict()["mmsMessage"]
    assert mms == {
        "subject": "Hello",
        "attachments": [
            {"contentType": "image/png", "data": "BASE64DATA"},
        ],
    }
    assert "text" not in mms
    assert "name" not in mms["attachments"][0]
