from email.message import EmailMessage

import pytest
from hamcrest import assert_that, contains_exactly, empty, has_length

from tegami.attachment import Attachment, Bytes
from tegami.content import Html, Multipart, Text
from tegami.email import Email
from tegami.headers import Subject
from tegami.sendgrid import Contents


def test_lists_text_and_html_alternatives():
    message = EmailMessage()
    Multipart(Text("plain words"), Html("<em>rich words</em>")).write(message)
    assert_that(
        Contents(message).json(),
        contains_exactly(
            {"type": "text/plain", "value": "plain words\n"},
            {"type": "text/html", "value": "<em>rich words</em>\n"},
        ),
        "Contents must list every text alternative with its type",
    )


def test_skips_text_attachments():
    message = EmailMessage()
    Text("only body").write(message)
    Attachment("notes.txt", Bytes(b"attached text")).write(message)
    assert_that(
        Contents(message).json(),
        has_length(1),
        "Contents must not treat a text attachment as body",
    )


# TODO: Bug: Contents crashes on an email without a body,
# see https://github.com/lymagics/tegami/pull/81
@pytest.mark.skip(
    reason="Bug: Contents crashes on an email without a body, "
    "see https://github.com/lymagics/tegami/pull/81"
)
def test_lists_nothing_for_email_without_body():
    assert_that(
        Contents(Email(Subject("Ping — subject only")).mime()).json(),
        empty(),
        "Contents must list no body parts when the email has no body",
    )
