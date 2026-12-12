"""Notifier adapter: sends the alert by e-mail through Amazon SES."""
from __future__ import annotations

from email.utils import formataddr

import boto3

from domain.entities.promotion import PromotionGroups
from infra.formatters.alert_formatter import build_html, build_subject, build_text


class SesNotifier:
    def __init__(
        self,
        sender: str,
        recipients: list[str],
        club_member: bool = False,
        sender_name: str = "Radar de Milhas",
        client=None,
    ) -> None:
        self.sender = sender
        self.sender_name = sender_name
        self.recipients = recipients
        self.club_member = club_member
        self.client = client or boto3.client("ses")

    def send(self, groups: PromotionGroups) -> None:
        self.client.send_email(
            # "Radar de Milhas <address>" so the inbox shows the radar, not the bare address.
            # formataddr encodes non-ASCII names; the IAM ses:FromAddress condition still
            # checks only the address part.
            Source=formataddr((self.sender_name, self.sender)) if self.sender_name else self.sender,
            Destination={"ToAddresses": self.recipients},
            Message={
                "Subject": {"Data": build_subject(groups), "Charset": "UTF-8"},
                "Body": {
                    "Text": {"Data": build_text(groups, self.club_member), "Charset": "UTF-8"},
                    "Html": {"Data": build_html(groups, self.club_member), "Charset": "UTF-8"},
                },
            },
        )
