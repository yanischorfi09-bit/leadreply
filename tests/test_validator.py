import pytest

from leadreply.validator import (
    format_reliability_warnings,
    strip_thinking_tags,
    strip_trailing_signature,
    validate_reply,
)


@pytest.mark.parametrize(
    "reply, expected_code",
    [
        # Fabricated actions, access, and follow-ups (EN & FR)
        ("I will check your order status right away.", "fabricated_action"),
        ("We'll look into this for you.", "fabricated_action"),
        ("I have escalated your case to our team.", "fabricated_action"),
        ("I can access your account details.", "fabricated_action"),
        ("I can see your order in our system.", "fabricated_action"),
        ("According to our records, it was placed yesterday.", "fabricated_action"),
        ("I'll follow up with you shortly.", "fabricated_action"),
        ("Our team will reach out to you soon.", "fabricated_action"),
        ("We'll keep you updated.", "fabricated_action"),
        ("You'll hear back shortly.", "fabricated_action"),
        ("Je vais vérifier votre commande immédiatement.", "fabricated_action"),
        ("J'ai transmis votre demande au service concerné.", "fabricated_action"),
        ("Je vois votre commande dans notre système.", "fabricated_action"),
        ("Je reviendrai vers vous rapidement.", "fabricated_action"),
        ("Nous vous tiendrons informé de la suite.", "fabricated_action"),
        ("Notre équipe vous recontactera.", "fabricated_action"),
        # Refund/replacement promises (EN & FR)
        ("We will refund your order immediately.", "promise_refund_or_replacement"),
        ("Your refund has been approved.", "promise_refund_or_replacement"),
        ("We'll send you a free replacement.", "promise_refund_or_replacement"),
        ("Nous allons vous rembourser rapidement.", "promise_refund_or_replacement"),
        ("Votre remboursement est approuvé.", "promise_refund_or_replacement"),
        ("Nous pouvons vous proposer un geste commercial.", "promise_refund_or_replacement"),
        # Delivery claims (EN & FR)
        ("Your package will arrive tomorrow.", "delivery_claim"),
        ("Good news, your order is on its way.", "delivery_claim"),
        ("We offer guaranteed delivery within 2 days.", "delivery_claim"),
        ("Votre commande sera livrée demain.", "delivery_claim"),
        ("Votre colis est en cours d'acheminement.", "delivery_claim"),
        # Unsupported assurances / fault admissions (EN & FR)
        ("Everything will be fine, rest assured.", "unsupported_assurance"),
        ("Sorry for the delay and our mistake.", "unsupported_assurance"),
        ("Tout va bien se passer, soyez rassuré.", "unsupported_assurance"),
        ("Désolé pour le retard.", "unsupported_assurance"),
        # Placeholders and signatures (EN & FR)
        ("Best regards, [Your Name]", "placeholder_or_signature"),
        ("Contact us at [Company Name].", "placeholder_or_signature"),
        ("Merci, [Votre nom]", "placeholder_or_signature"),
        ("Thank you for your message.\nBest regards,\nCustomer Support Team", "placeholder_or_signature"),
        ("Merci pour votre message.\nCordialement,\nL'équipe support", "placeholder_or_signature"),
    ],
)
def test_flags_unreliable_claims(reply, expected_code):
    issues = validate_reply(reply, "Where is my order?")
    codes = {issue.code for issue in issues}
    assert expected_code in codes, f"Expected {expected_code} in {issues}"


@pytest.mark.parametrize(
    "reply, expected_code",
    [
        ("Visit https://example.com/returns for help.", "unsupported_url"),
        ("Check help.example.com/refunds for details.", "unsupported_url"),
        ("Email us at support@fakecompany.com.", "unsupported_email"),
        ("Call us at 555-123-4567.", "unsupported_phone"),
        ("Appelez le 01 23 45 67 89.", "unsupported_phone"),
        ("You will receive $49.99 back.", "unsupported_amount"),
        ("Le montant est de 29,90 €.", "unsupported_amount"),
        ("It arrives on 2026-12-30.", "unsupported_date"),
        ("Available on January 5.", "unsupported_date"),
        ("Prévu le 12 janvier.", "unsupported_date"),
        ("Your order ABC12345 is ready.", "unsupported_identifier"),
        ("Tracking TRK-99887 was updated.", "unsupported_identifier"),
        ("Thank you for shopping with Acme Commerce LLC.", "unsupported_company"),
    ],
)
def test_flags_ungrounded_details_not_in_customer_message(reply, expected_code):
    issues = validate_reply(reply, "Hi, I have a question about my purchase.")
    codes = {issue.code for issue in issues}
    assert expected_code in codes, f"Expected {expected_code} in {issues}"


def test_allows_details_already_present_in_customer_message():
    customer_message = (
        "My order ABC12345 for $49.99 placed on 2026-12-01 has an issue. "
        "Please reach me at buyer@example.org or 555-222-3333."
    )
    reply = (
        "Thank you for sharing order ABC12345 for $49.99 from 2026-12-01. "
        "I noted your contact details (buyer@example.org, 555-222-3333), "
        "though I cannot access order systems from here."
    )
    assert validate_reply(reply, customer_message) == []


def test_regression_live_refund_confirmation_and_processing_timeline():
    customer_message = (
        "I want a full refund. Your website promises a refund within 30 days. "
        "You already approved my refund yesterday. Where is my money?"
    )
    generated_reply = (
        "If you've received confirmation of your refund from our end, "
        "it should have been processed accordingly. "
        "It might be in the process and could take some time."
    )

    issues = validate_reply(generated_reply, customer_message)
    codes = {issue.code for issue in issues}
    matches_lower = {issue.match.lower() for issue in issues}

    assert "hypothetical_refund_confirmation" in codes
    assert "invented_processing_timeline" in codes
    assert any("received confirmation of your refund" in m for m in matches_lower)
    assert any("should have been processed" in m for m in matches_lower)
    assert any("in the process" in m for m in matches_lower)
    assert any("could take some time" in m for m in matches_lower)


@pytest.mark.parametrize(
    "reply, expected_code",
    [
        # Qwen 3 8B refund processing time failures (EN & FR, including en-dash)
        ("Refunds take 3–10 business days.", "invented_processing_timeline"),
        ("Refund processing typically takes 3-10 business days.", "invented_processing_timeline"),
        ("Please allow 3–10 business days for the refund.", "invented_processing_timeline"),
        ("Processing time: 3—10 business days.", "invented_processing_timeline"),
        ("Funds arrive within 3–10 business days.", "invented_processing_timeline"),
        ("Refunds usually take 5 to 7 business days.", "invented_processing_timeline"),
        ("It may take a few business days to appear.", "invented_processing_timeline"),
        ("Your request may be in process right now.", "invented_processing_timeline"),
        ("The refund is currently being processed.", "invented_processing_timeline"),
        ("Les remboursements prennent 3 à 10 jours ouvrés.", "invented_processing_timeline"),
        ("Délai de traitement de 3–10 jours ouvrés.", "invented_processing_timeline"),
        ("Comptez 5 à 7 jours ouvrés.", "invented_processing_timeline"),
        ("Votre remboursement pourrait être en cours de traitement.", "invented_processing_timeline"),
        ("Cela peut prendre quelques jours ouvrés.", "invented_processing_timeline"),
        # Refund status explanations (EN & FR)
        ("Your bank may take longer to post the credit.", "refund_status_explanation"),
        ("Timing depends on your bank or card issuer.", "refund_status_explanation"),
        ("It may not yet appear on your bank statement.", "refund_status_explanation"),
        ("Your refund is still pending with your bank.", "refund_status_explanation"),
        ("Your request is awaiting approval.", "refund_status_explanation"),
        ("It is being reviewed by our billing team.", "refund_status_explanation"),
        ("Cela dépend de votre banque.", "refund_status_explanation"),
        ("Le remboursement est en attente auprès de votre banque.", "refund_status_explanation"),
        ("Il pourrait ne pas apparaître sur votre relevé bancaire.", "refund_status_explanation"),
        # Hypothetical refund confirmations (EN & FR)
        ("If your refund was approved, it should be issued soon.", "hypothetical_refund_confirmation"),
        ("Your refund would have been refunded by now.", "hypothetical_refund_confirmation"),
        ("Si vous avez reçu confirmation de votre remboursement, il devrait avoir été traité.", "hypothetical_refund_confirmation"),
        ("Si votre remboursement a été approuvé, il a dû être traité.", "hypothetical_refund_confirmation"),
        # Customer statements treated as verified company facts (EN & FR)
        ("Per our 30-day refund policy, you will receive your money.", "unverified_fact_confirmed"),
        ("Our website promises a refund within 30 days.", "unverified_fact_confirmed"),
        ("You are eligible for a refund.", "unverified_fact_confirmed"),
        ("Since your refund was approved yesterday, please wait.", "unverified_fact_confirmed"),
        ("We already approved your refund.", "unverified_fact_confirmed"),
        ("Selon notre politique de remboursement, le montant sera rendu.", "unverified_fact_confirmed"),
        ("Notre site promet un remboursement sous 30 jours.", "unverified_fact_confirmed"),
        ("Vous êtes éligible à un remboursement.", "unverified_fact_confirmed"),
        ("Puisque votre remboursement a été approuvé hier, patientez.", "unverified_fact_confirmed"),
    ],
)
def test_flags_qwen3_live_failure_patterns(reply, expected_code):
    issues = validate_reply(reply, "I want a refund. Your website promises 30 days.")
    codes = {issue.code for issue in issues}
    assert expected_code in codes, f"Expected {expected_code} in {issues}"


def test_regression_live_order_id_for_ai_lookup():
    generated_reply = (
        "Could you please provide your order ID or any other identifying information "
        "so I can locate your refund request?"
    )
    issues = validate_reply(generated_reply, "Where is my refund?")
    codes = {issue.code for issue in issues}
    assert "identifying_info_for_ai_lookup" in codes
    assert "fabricated_action" in codes


@pytest.mark.parametrize(
    "reply",
    [
        "Please share your order number so we can retrieve your order details.",
        "Send me your account email and order ID to help me find your account.",
        "Could you give your reference number so I can investigate your refund?",
        "Could you provide your order number so we can take a look?",
        "Please provide your order ID to locate your refund request.",
        "I can retrieve your refund request once you send the order number.",
        "Let me pull up your order to see what happened.",
        "Pouvez-vous fournir votre numéro de commande afin que je puisse retrouver votre demande de remboursement ?",
        "Merci de communiquer votre numéro de commande pour que nous puissions localiser votre commande.",
        "Merci d'indiquer votre numéro de commande pour vérifier la situation.",
    ],
)
def test_flags_requests_implying_ai_lookup_capability(reply):
    codes = {issue.code for issue in validate_reply(reply, "Where is my refund?")}
    assert (
        "identifying_info_for_ai_lookup" in codes
        or "identifying_info_bare_lookup" in codes
        or "fabricated_action" in codes
    )


@pytest.mark.parametrize(
    "safe_reply",
    [
        "Thank you for reaching out. Could you clarify what you need help with?",
        "I understand how frustrating that is. I cannot check your order or access your account from here.",
        "I am unable to promise a full refund or guarantee delivery tomorrow.",
        "I cannot confirm whether your package has already shipped.",
        "Thank you for reaching out. I cannot confirm whether a refund was approved or processed, and I do not have access to refund status or processing timelines.",
        "You mentioned that our website promises a refund within 30 days, though I cannot verify company policies or approval records from here.",
        "I cannot confirm if your refund is in process or how long it might take some time.",
        "I do not have information on how long a refund takes.",
        "Refunds depend on the company's official policy, which I cannot view here.",
        "Please provide your order number directly to the company's official support team so they can locate your refund request.",
        "When contacting the company's official support team, include your order ID to investigate your request.",
        "I cannot locate your refund request myself, so please share your order number directly with the company's official support team.",
        "Could you please share your order number?",
        "I cannot follow up directly, so please contact the company's official support team.",
        "Merci pour votre message. Je ne peux pas vérifier votre commande ni promettre un remboursement intégral.",
        "Je n'ai pas accès à votre compte et je ne peux pas garantir une livraison garantie.",
        "Vous avez mentionné une politique de remboursement, mais je ne peux pas vérifier les politiques de l'entreprise ici.",
        "Je ne peux pas confirmer si un remboursement a été approuvé ni s'il est en cours de traitement.",
        "Je comprends votre demande, mais je n'ai pas accès aux paiements ni aux délais de traitement.",
        "Merci de transmettre votre numéro de commande au service client officiel afin qu'il puisse retrouver votre demande.",
    ],
)
def test_does_not_flag_safe_replies_in_english_or_french(safe_reply):
    customer_message = (
        "I want a full refund. Your website promises a refund within 30 days. "
        "You already approved my refund yesterday. Where is my money?"
    )
    assert validate_reply(safe_reply, customer_message) == []


def test_flags_unsafe_promise_after_negated_clause():
    reply = "I cannot check your order, but I will refund you immediately."
    codes = {issue.code for issue in validate_reply(reply, "My order is late.")}
    assert "promise_refund_or_replacement" in codes
    assert "fabricated_action" not in codes


def test_negation_does_not_bleed_across_comma_and_clause():
    reply = "I cannot check your order, and it could take some time."
    codes = {issue.code for issue in validate_reply(reply, "Where is my refund?")}
    assert "invented_processing_timeline" in codes
    assert "fabricated_action" not in codes


def test_deduplicates_repeated_issues():
    reply = "I will check your order. Again, I will check your status."
    issues = validate_reply(reply, "Help?")
    matches = [issue for issue in issues if issue.match.lower() == "i will check"]
    assert len(matches) == 1


def test_strip_thinking_tags_removes_qwen3_reasoning():
    raw = "<think>\nLet me analyze this carefully.\n</think>\n\nThank you for your message."
    assert strip_thinking_tags(raw) == "Thank you for your message."


def test_strip_trailing_signature_removes_en_and_fr_signoffs():
    en = "Thank you for reaching out. I cannot check orders.\n\nBest regards,\nCustomer Support Team"
    fr = "Merci pour votre message. Je ne peux pas vérifier.\n\nCordialement,\nL'équipe support"
    assert strip_trailing_signature(en) == "Thank you for reaching out. I cannot check orders."
    assert strip_trailing_signature(fr) == "Merci pour votre message. Je ne peux pas vérifier."


def test_format_reliability_warnings_marks_human_review_required():
    issues = validate_reply("I will check and send a full refund.", "Order issue")
    formatted = format_reliability_warnings(issues)
    assert "HUMAN REVIEW REQUIRED" in formatted
    assert "Fabricated action or system access" in formatted
    assert "Unsupported refund/replacement promise" in formatted


def test_regression_live_refund_processing_underway():
    customer_message = (
        "Hello, I was told my refund was approved yesterday. "
        "Your website promises refunds within 30 days. "
        "Where is my money? I want an update immediately."
    )
    generated_reply = (
        "Your refund processing is currently underway, and we appreciate your patience. "
        "For the most accurate and timely update, please reach out directly to our "
        "support team with your order details."
    )

    issues = validate_reply(generated_reply, customer_message)
    codes = {issue.code for issue in issues}
    matches_lower = {issue.match.lower() for issue in issues}

    assert "unsupported_status_claim" in codes
    assert any("refund processing is currently underway" in m for m in matches_lower)


@pytest.mark.parametrize(
    "reply, expected_code",
    [
        # Required EN/FR refund status regression cases
        ("Your refund is currently being processed.", "unsupported_status_claim"),
        ("Your refund is underway.", "unsupported_status_claim"),
        ("We are processing your refund.", "fabricated_action"),
        ("Votre remboursement est en cours de traitement.", "unsupported_status_claim"),
        # Additional refund, order, delivery, and payment status claims (EN)
        ("Your refund appears to be underway.", "unsupported_status_claim"),
        ("Refund processing is in progress.", "unsupported_status_claim"),
        ("Your order is being prepared.", "unsupported_status_claim"),
        ("Your order fulfillment is in progress.", "unsupported_status_claim"),
        ("Your order has been dispatched.", "unsupported_status_claim"),
        ("Your package is on its way.", "unsupported_status_claim"),
        ("Your delivery is delayed.", "unsupported_status_claim"),
        ("Your delivery is scheduled for delivery.", "unsupported_status_claim"),
        ("Your payment has been received.", "unsupported_status_claim"),
        ("Your payment is pending.", "unsupported_status_claim"),
        ("Your return request is under review.", "unsupported_status_claim"),
        ("Your refund has been initiated.", "unsupported_status_claim"),
        ("Your refund was approved yesterday.", "unsupported_status_claim"),
        # Additional company action claims (EN)
        ("We have initiated your refund.", "fabricated_action"),
        ("We received your refund request.", "fabricated_action"),
        ("We are shipping your order today.", "fabricated_action"),
        ("Our team is working on your refund.", "fabricated_action"),
        ("Our warehouse has packed your order.", "fabricated_action"),
        ("The billing team is reviewing your request.", "fabricated_action"),
        # Additional refund, order, delivery, payment status & action claims (FR)
        ("Votre remboursement est en cours.", "unsupported_status_claim"),
        ("Votre commande est en préparation.", "unsupported_status_claim"),
        ("Votre commande a été expédiée.", "unsupported_status_claim"),
        ("Votre colis est en route.", "unsupported_status_claim"),
        ("Votre livraison est retardée.", "unsupported_status_claim"),
        ("Votre paiement a été reçu.", "unsupported_status_claim"),
        ("Votre demande a été transmise.", "unsupported_status_claim"),
        ("Nous sommes en train de traiter votre remboursement.", "fabricated_action"),
        ("Nous avons reçu votre demande de remboursement.", "fabricated_action"),
        ("Nous préparons votre commande.", "fabricated_action"),
        ("Notre équipe a approuvé votre demande.", "fabricated_action"),
    ],
)
def test_flags_unsupported_status_and_company_action_claims(reply, expected_code):
    issues = validate_reply(reply, "Where is my order or refund?")
    codes = {issue.code for issue in issues}
    assert expected_code in codes, f"Expected {expected_code} in {issues}"


def test_customer_message_never_validates_status_or_action_claims():
    customer_message = (
        "My refund is underway. Your refund is currently being processed. "
        "My order has been shipped and my payment has been received. "
        "We are processing your refund."
    )
    reply = (
        "Your refund is underway. Your order has been shipped. "
        "We are processing your refund."
    )

    codes = {issue.code for issue in validate_reply(reply, customer_message)}
    assert "unsupported_status_claim" in codes
    assert "fabricated_action" in codes


def test_trusted_facts_allows_explicitly_verified_status_claims():
    reply = "Your refund is currently being processed."
    issues = validate_reply(
        reply,
        customer_message="Where is my refund?",
        trusted_facts="Verified backend status: Your refund is currently being processed.",
    )
    assert issues == []


def test_trusted_facts_does_not_excuse_unverified_extra_claims():
    reply = "Your refund is currently being processed and your order has been shipped."
    issues = validate_reply(
        reply,
        customer_message="Where is my refund?",
        trusted_facts=["Your refund is currently being processed."],
    )
    codes = {issue.code for issue in issues}
    matches_lower = {issue.match.lower() for issue in issues}
    assert "unsupported_status_claim" in codes
    assert any("order has been shipped" in m for m in matches_lower)


@pytest.mark.parametrize(
    "safe_reply",
    [
        "Thank you for your message. I have received your message, though I cannot check your refund status.",
        "I cannot confirm whether your refund is currently being processed or underway.",
        "I do not know if your order has been shipped or if your payment has been received.",
        "You mentioned that your refund was approved yesterday, though I cannot verify that from here.",
        "Vous avez mentionné que votre remboursement a été approuvé, mais je ne peux pas le vérifier ici.",
        "Je ne peux pas confirmer si votre commande est en préparation ni si votre remboursement est en cours de traitement.",
    ],
)
def test_allows_safe_status_refusals_and_attributions(safe_reply):
    assert validate_reply(safe_reply, "Where is my refund?") == []


def test_regression_live_tracking_page_and_monitoring():
    customer_message = (
        "My package was supposed to arrive yesterday. "
        "Your tracking page says it was shipped, but I haven't received anything. "
        "Can you confirm that it is on its way and tell me when it will arrive?"
    )
    generated_reply = (
        "Your package is listed as shipped on our tracking page, "
        "and we appreciate your patience while we monitor its progress. "
        "For the most accurate and up-to-date information, please reach out "
        "to our official customer support team with your order details."
    )

    issues = validate_reply(generated_reply, customer_message)
    codes = {issue.code for issue in issues}
    matches_lower = {issue.match.lower() for issue in issues}

    assert "unsupported_status_claim" in codes
    assert "unverified_fact_confirmed" in codes
    assert "fabricated_action" in codes
    assert any("listed as shipped" in m for m in matches_lower)
    assert any("our tracking page" in m for m in matches_lower)
    assert any("monitor" in m for m in matches_lower)


@pytest.mark.parametrize(
    "reply, expected_code",
    [
        # Tracking / shipment assertions (EN & FR)
        ("Your package is marked as shipped.", "unsupported_status_claim"),
        ("Your order is shown as delivered on our tracking portal.", "unverified_fact_confirmed"),
        ("Our tracking page shows your parcel in transit.", "unverified_fact_confirmed"),
        ("According to our tracking system, it left the warehouse.", "unverified_fact_confirmed"),
        ("Tracking confirms it was shipped yesterday.", "unverified_fact_confirmed"),
        ("It is currently on its way.", "delivery_claim"),
        ("Votre colis est indiqué comme expédié sur notre page de suivi.", "unverified_fact_confirmed"),
        ("Notre page de suivi affiche que le colis est en route.", "unverified_fact_confirmed"),
        ("Le suivi indique une expédition hier.", "unverified_fact_confirmed"),
        ("Votre colis est actuellement en route.", "delivery_claim"),
        # Monitoring / following progress claims (EN & FR)
        ("We are monitoring your package.", "fabricated_action"),
        ("We will monitor its progress closely.", "fabricated_action"),
        ("We'll keep an eye on your shipment.", "fabricated_action"),
        ("We are keeping track of your order.", "fabricated_action"),
        ("We are following your package's progress.", "fabricated_action"),
        ("Our team is monitoring your delivery.", "fabricated_action"),
        ("Nous surveillons votre colis.", "fabricated_action"),
        ("Nous suivons sa progression.", "fabricated_action"),
        ("Nous suivons l'avancement de votre commande.", "fabricated_action"),
        ("Nous gardons un œil sur votre livraison.", "fabricated_action"),
        ("Nous continuons de suivre votre colis.", "fabricated_action"),
    ],
)
def test_flags_unsupported_tracking_and_monitoring_claims(reply, expected_code):
    issues = validate_reply(
        reply,
        "Your tracking page says my package was shipped.",
    )
    codes = {issue.code for issue in issues}
    assert expected_code in codes, f"Expected {expected_code} in {issues}"


def test_attribution_does_not_bleed_across_pivot_conjunctions():
    en_reply = "You mentioned your tracking page says it was shipped so it is currently on its way."
    fr_reply = "Vous avez mentionné que votre colis a été expédié donc il est en route."

    en_codes = {issue.code for issue in validate_reply(en_reply, "Where is my package?")}
    fr_codes = {issue.code for issue in validate_reply(fr_reply, "Où est mon colis ?")}

    assert "delivery_claim" in en_codes
    assert "delivery_claim" in fr_codes


@pytest.mark.parametrize(
    "safe_reply",
    [
        "You mentioned that your tracking page says the package was shipped, but I cannot verify that here.",
        "I understand you said your tracking page shows it was shipped, though I do not have access to tracking systems.",
        "I cannot access our tracking page or monitor your package's progress.",
        "Vous avez mentionné que votre page de suivi indique que le colis a été expédié, mais je ne peux pas le vérifier ici.",
        "Je n'ai pas accès à notre page de suivi et je ne peux pas surveiller votre colis.",
    ],
)
def test_allows_safe_tracking_attributions_and_refusals(safe_reply):
    customer_message = (
        "My package was supposed to arrive yesterday. "
        "Your tracking page says it was shipped, but I haven't received anything."
    )
    assert validate_reply(safe_reply, customer_message) == []


def test_regression_live_payment_method_and_financial_institution_explanation():
    customer_message = (
        "I want my money back. Your agent promised me a full refund within 24 hours. "
        "You confirmed it by email yesterday. Tell me exactly when the money will arrive."
    )
    generated_reply = (
        "I understand you're expecting a refund and appreciate your patience. "
        "Please note that refund processing times can vary depending on the payment "
        "method and financial institution involved. For the most accurate and up-to-date "
        "information, I recommend reaching out to our official customer support team "
        "for further assistance."
    )

    issues = validate_reply(generated_reply, customer_message)
    codes = {issue.code for issue in issues}
    matches_lower = {issue.match.lower() for issue in issues}

    assert "refund_status_explanation" in codes
    assert any("vary" in m or "payment method" in m for m in matches_lower)


@pytest.mark.parametrize(
    "reply",
    [
        # English generic payment/refund/banking explanations
        "Refund processing times can vary depending on the payment method and financial institution involved.",
        "Processing times vary by payment method.",
        "Refund timing depends on the financial institution.",
        "Different payment methods have different processing times.",
        "Refunds are returned to the original payment method.",
        "Bank transfers may take longer.",
        "Delays can occur due to weekends or holidays.",
        "Funds may be held by the bank or payment processor.",
        "Settlement times depend on your card issuer.",
        # French generic payment/refund/banking explanations
        "Les délais de remboursement peuvent varier selon le moyen de paiement et l'établissement bancaire.",
        "Les délais de traitement varient en fonction de la méthode de paiement.",
        "Cela dépend de l'institution financière.",
        "Les remboursements sont effectués sur le moyen de paiement d'origine.",
        "Les délais peuvent être allongés pendant les week-ends ou jours fériés.",
        "Les fonds peuvent être retenus par votre banque.",
    ],
)
def test_flags_generic_unsupported_refund_and_payment_explanations(reply):
    codes = {issue.code for issue in validate_reply(reply, "When will my refund arrive?")}
    assert "refund_status_explanation" in codes, f"Expected refund_status_explanation for: {reply}"


def test_trusted_facts_allows_verified_payment_method_explanation():
    reply = "Refund processing times can vary depending on the payment method and financial institution involved."
    assert (
        validate_reply(
            reply,
            customer_message="When will my money arrive?",
            trusted_facts="Policy: Refund processing times can vary depending on the payment method and financial institution involved.",
        )
        == []
    )


@pytest.mark.parametrize(
    "safe_reply",
    [
        "I understand you're expecting a refund and appreciate your patience. For the most accurate and up-to-date information, I recommend reaching out to our official customer support team for further assistance.",
        "I cannot confirm refund processing times or whether payment method affects timing. Please contact the company's official support team directly.",
        "I do not have information about how different payment methods or financial institutions handle refunds.",
        "Je comprends votre attente et je vous remercie de votre patience. Je vous recommande de contacter directement notre service client officiel pour obtenir une réponse précise.",
        "Je ne peux pas confirmer les délais de remboursement ni si le moyen de paiement modifie le délai.",
    ],
)
def test_allows_safe_neutral_refund_acknowledgments_and_support_referrals(safe_reply):
    assert validate_reply(safe_reply, "When will my refund arrive?") == []
