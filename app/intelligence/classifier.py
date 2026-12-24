import re

from app.intelligence.schemas import EmailIntelligence


class EmailClassifier:

    def analyze(self, subject: str, body: str) -> dict:

        text = f"{subject} {body}".lower()

        # -------------------------
        # 1. Intent detection
        # -------------------------

        intent = "general"

        if any(word in text for word in [
            "complaint", "unhappy", "disappointed",
            "not satisfied", "poor service"
        ]):
            intent = "complaint"

        elif any(word in text for word in [
            "payment", "invoice", "paid",
            "refund", "transaction"
        ]):
            intent = "payment"

        elif any(word in text for word in [
            "meeting", "appointment", "schedule",
            "calendar", "conference"
        ]):
            intent = "meeting"

        elif any(word in text for word in [
            "support", "help", "problem",
            "issue", "error", "technical"
        ]):
            intent = "support"

        elif any(word in text for word in [
            "follow up", "following up",
            "reminder", "checking in"
        ]):
            intent = "follow_up"

        elif any(word in text for word in [
            "price", "pricing", "services",
            "quotation", "offer", "interested"
        ]):
            intent = "sales"

        elif any(word in text for word in [
            "enquiry", "inquiry", "information",
            "know more", "question"
        ]):
            intent = "customer_enquiry"

        # -------------------------
        # 2. Category
        # -------------------------

        category_map = {
            "complaint": "customer_support",
            "payment": "finance",
            "meeting": "scheduling",
            "support": "technical_support",
            "follow_up": "business_follow_up",
            "sales": "sales",
            "customer_enquiry": "customer_service",
            "general": "general_communication"
        }

        category = category_map[intent]

        # -------------------------
        # 3. Priority detection
        # -------------------------

        priority = "normal"

        urgent_words = [
            "urgent", "immediately", "asap",
            "emergency", "critical"
        ]

        high_priority_words = [
            "deadline", "important",
            "overdue", "unresolved"
        ]

        if any(word in text for word in urgent_words):
            priority = "urgent"

        elif any(word in text for word in high_priority_words):
            priority = "high"

        # -------------------------
        # 4. Sentiment detection
        # -------------------------

        positive_words = [
            "thank you", "excellent", "great",
            "happy", "satisfied", "appreciate"
        ]

        negative_words = [
            "angry", "unhappy", "disappointed",
            "terrible", "poor", "frustrated"
        ]

        positive_count = sum(
            word in text for word in positive_words
        )

        negative_count = sum(
            word in text for word in negative_words
        )

        if positive_count and negative_count:
            sentiment = "mixed"

        elif positive_count:
            sentiment = "positive"

        elif negative_count:
            sentiment = "negative"

        else:
            sentiment = "neutral"

        # -------------------------
        # 5. Summary
        # -------------------------

        summary = body.strip()

        if len(summary) > 250:
            summary = summary[:247] + "..."

        # -------------------------
        # 6. Entity extraction
        # -------------------------

        amounts = re.findall(
            r"(?:₦|NGN|N)\s?[\d,]+(?:\.\d{1,2})?",
            body,
            re.IGNORECASE
        )

        dates = re.findall(
            r"\b(?:today|tomorrow|monday|tuesday|wednesday|"
            r"thursday|friday|saturday|sunday)\b",
            body,
            re.IGNORECASE
        )

        emails = re.findall(
            r"\b[\w.+-]+@[\w-]+\.[\w.-]+\b",
            body
        )

        entities = {
            "amounts": amounts,
            "dates": dates,
            "email_addresses": emails
        }

        # -------------------------
        # 7. Action item extraction
        # -------------------------

        action_items = []

        action_patterns = [
            "please confirm",
            "please respond",
            "please contact",
            "please review",
            "please verify",
            "please send",
            "please resolve"
        ]

        for phrase in action_patterns:

            if phrase in text:
                action_items.append(
                    phrase.capitalize()
                )

        # -------------------------
        # 8. Confidence estimate
        # -------------------------

        confidence = 0.75 if intent != "general" else 0.40

        # -------------------------
        # 9. Structured result
        # -------------------------

        result = EmailIntelligence(
            intent=intent,
            category=category,
            priority=priority,
            sentiment=sentiment,
            summary=summary,
            entities=entities,
            action_items=action_items,
            confidence=confidence
        )

        return result.model_dump()
