---
name: send-email
description: Draft a subject and body and send an email to a recipient using send_email.
---

# Email Drafting & Sending Workflow

Use this skill whenever the user asks to send an email.

## Steps
1. **Validate mandatory inputs**:
   - Recipient email address (`to_email`)
   - What the email is about (topic, message, or purpose)
   - If **either** is missing, ask the user to provide it and **do not** call `send_email` yet.
2. If the user references personal data, past plans, or uploaded notes, call `search_documents` with `user_id` to gather the details.
3. Generate a clear, concise `subject` and well-structured `body` based on what the email is about.
4. Call `send_email(to_email, subject, body)`.
5. Confirm to the user that the email was sent, including the recipient and subject.
