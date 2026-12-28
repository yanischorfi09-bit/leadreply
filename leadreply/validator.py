"""Deterministic checks and sanitization for fabricated actions, promises, and unsupported claims."""

from collections.abc import Sequence
from dataclasses import dataclass
import re


@dataclass(frozen=True)
class ReliabilityIssue:
    code: str
    category: str
    match: str
    message: str


_CLAUSE_BREAK_RE = re.compile(r"[.!?\n;]|,(?!\s*(?:or|ou)\b)")
_ATTRIBUTION_PIVOT_RE = re.compile(
    r"\b(?:but|however|though|although|whereas|while|so|therefore|thus|hence|"
    r"meaning|which\s+means|mais|cependant|toutefois|alors\s+que|tandis\s+que|"
    r"pendant\s+que|donc|ce\s+qui\s+signifie)\b",
    re.IGNORECASE,
)
_NEGATION_RE = re.compile(
    r"\b("
    r"not|n't|never|cannot|can't|won't|don't|doesn't|didn't|isn't|aren't|"
    r"no\s+access|no\s+ability|unable\s+to|not\s+able\s+to|do\s+not|"
    r"will\s+not|would\s+not|cannot\s+guarantee|without|"
    r"ne\s+peux\s+pas|ne\s+pouvons\s+pas|ne\s+peut\s+pas|"
    r"n'ai\s+pas|n'avons\s+pas|ne\s+suis\s+pas|ne\s+sommes\s+pas|"
    r"ne\s+vais\s+pas|n'allons\s+pas|ne\s+pas|jamais|sans|impossible\s+de"
    r")\b",
    re.IGNORECASE,
)
_ATTRIBUTION_RE = re.compile(
    r"\b("
    r"you\s+(?:mentioned|stated|said|noted|wrote|reported|indicated|claimed|asked\s+about)|"
    r"from\s+(?:your|what\s+you)\s+(?:message|wrote|said|stated|mentioned)|"
    r"vous\s+(?:avez\s+)?(?:mentionn[ée]|indiqu[ée]|dit|ecrit|[ée]crit|signal[ée]|pr[ée]cis[ée])|"
    r"d'apr[èe]s\s+votre\s+message|selon\s+(?:votre\s+message|vos\s+dires)"
    r")\b",
    re.IGNORECASE,
)

_DASH_OR_TO = r"(?:\s*(?:to|à|a|-|–|—|−)\s*)"
_TIME_UNIT_EN = r"(?:business\s+days?|working\s+days?|hours?|days?|weeks?)"
_TIME_UNIT_FR = r"(?:jours?\s+ouvr[ée]s?|heures?|jours?|semaines?)"
_DURATION_EN = (
    rf"(?:some\s+time|a\s+(?:little\s+|short\s+)?(?:while|time|bit|moment)|"
    rf"(?:a\s+few|several)\s+{_TIME_UNIT_EN}|"
    rf"up\s+to\s+\d+(?:{_DASH_OR_TO}\d+)?\s+{_TIME_UNIT_EN}|"
    rf"\d+{_DASH_OR_TO}\d+\s+{_TIME_UNIT_EN}|"
    rf"\d+\s+{_TIME_UNIT_EN})"
)
_DURATION_FR = (
    rf"(?:du\s+temps|un\s+(?:peu\s+de\s+)?temps|"
    rf"quelques\s+{_TIME_UNIT_FR}|"
    rf"jusqu'[àa]\s+\d+(?:{_DASH_OR_TO}\d+)?\s+{_TIME_UNIT_FR}|"
    rf"\d+{_DASH_OR_TO}\d+\s+{_TIME_UNIT_FR}|"
    rf"\d+\s+{_TIME_UNIT_FR})"
)

_OFFICIAL_SUPPORT_RE = re.compile(
    r"\b("
    r"(?:official|company(?:'s)?|merchant(?:'s)?|store(?:'s)?)\s+(?:customer\s+)?support(?:\s+team|\s+channel)?|"
    r"service\s+client\s+officiel|support\s+officiel"
    r")\b",
    re.IGNORECASE,
)

_STATUS_SUBJECT_EN = (
    r"(?:(?:your|the|this|that)\s+)?"
    r"(?:refund|return|order|shipment|package|parcel|delivery|payment|transaction|"
    r"credit|reimbursement|claim|case|ticket|request|fulfillment)"
    r"(?:\s+(?:processing|request|status|approval|transfer|payout|fulfillment|"
    r"shipment|delivery|review|investigation|update|issue|case))?"
)
_STATUS_AUX_EN = (
    r"(?:is|are|was|were|has\s+been|have\s+been|had\s+been|"
    r"may\s+be|might\s+be|could\s+be|should\s+be|would\s+be|must\s+be|"
    r"appears?\s+to\s+be|seems?\s+to\s+be|appears?\s+to\s+have\s+been|"
    r"seems?\s+to\s+have\s+been|will\s+be)"
)
_STATUS_ADVERBS_EN = (
    r"(?:\s+(?:currently|now|still|already|actively|officially|successfully|"
    r"fully|partially|almost|nearly|just|recently|presently))*"
)
_STATUS_PREDICATE_EN = (
    r"(?:"
    r"underway|"
    r"in\s+(?:the\s+)?process(?:\s+of\s+being\s+\w+)?|"
    r"in\s+(?:progress|motion|transit|queue|review|preparation|fulfillment)|"
    r"under\s+(?:review|processing|investigation|way)|"
    r"on\s+(?:its|the)\s+way|on\s+(?:hold|track|schedule)|"
    r"out\s+for\s+delivery|moving\s+(?:forward|along)|making\s+its\s+way|"
    r"queued|pending|delayed|backordered|"
    r"awaiting\s+(?:approval|review|confirmation|processing|dispatch|shipment|pickup|payment)|"
    r"being\s+(?:processed|handled|reviewed|investigated|prepared|packed|packaged|"
    r"dispatched|shipped|delivered|issued|refunded|transferred|released|credited|"
    r"completed|finalized|updated|worked\s+on|resolved|escalated|forwarded|sent(?:\s+out)?)|"
    r"(?:approved|confirmed|verified|received|submitted|logged|initiated|processed|"
    r"issued|refunded|credited|released|transferred|dispatched|shipped|delivered|"
    r"packed|prepared|completed|finalized|scheduled|canceled|cancelled|"
    r"declined|rejected|denied)(?:\s+(?:for\s+(?:delivery|shipment|dispatch|pickup|processing|refund)|out))?|"
    r"(?:listed|marked|shown|displayed|recorded|indicated|appearing|registered|flagged|updated)\s+"
    r"(?:as|to)\s+(?:shipped|dispatched|delivered|in\s+transit|on\s+its\s+way|out\s+for\s+delivery|"
    r"pending|delayed|processing|processed|approved|confirmed|completed|cancel+ed|refunded|prepared|packed|received)|"
    r"(?:listed|marked|shown|displayed|recorded|indicated|registered)\s+"
    r"(?:on|in)\s+(?:our|the)\s+(?:tracking|shipping|order|delivery)\s+(?:page|portal|system|records?)"
    r")"
)
_STATUS_SUBJECT_FR = (
    r"(?:(?:votre|le|la|ce|cette|un|une)\s+)?"
    r"(?:traitement(?:\s+(?:de\s+(?:votre|la|le)|du)\s+(?:remboursement|commande|paiement|demande|retour))?|"
    r"remboursement|commande|livraison|colis|exp[ée]dition|paiement|transaction|"
    r"demande(?:\s+de\s+(?:remboursement|retour|livraison))?|dossier|retour|avoir|virement|cr[ée]dit)"
)
_STATUS_AUX_FR = (
    r"(?:est|sont|a\s+[ée]t[ée]|ont\s+[ée]t[ée]|sera|seront|"
    r"semble(?:\s+(?:[êe]tre|avoir\s+[ée]t[ée]))?|"
    r"para[îi]t(?:\s+(?:[êe]tre|avoir\s+[ée]t[ée]))?|"
    r"pourrait\s+[êe]tre|peut\s+[êe]tre|doit\s+[êe]tre|devrait\s+[êe]tre)"
)
_STATUS_ADVERBS_FR = (
    r"(?:\s+(?:actuellement|encore|d[ée]j[àa]|toujours|bien|officiellement|maintenant|en\s+train\s+d'[êe]tre))*"
)
_STATUS_PREDICATE_FR = (
    r"(?:"
    r"en\s+cours(?:\s+(?:de\s+traitement|de\s+remboursement|de\s+pr[ée]paration|"
    r"d'exp[ée]dition|de\s+livraison|d'acheminement|de\s+v[ée]rification|d'examen|de\s+validation|d'[ée]tude))?|"
    r"en\s+(?:pr[ée]paration|attente|traitement|route|chemin|transit|livraison|retard|suspens|v[ée]rification)|"
    r"en\s+voie\s+de\s+(?:traitement|remboursement|livraison|finalisation)|"
    r"(?:trait[ée]e?s?|approuv[ée]e?s?|valid[ée]e?s?|confirm[ée]e?s?|v[ée]rifi[ée]e?s?|"
    r"examin[ée]e?s?|re[çc]ue?s?|initi[ée]e?s?|lanc[ée]e?s?|[ée]mise?s?|envoy[ée]e?s?|"
    r"exp[ée]di[ée]e?s?|livr[ée]e?s?|pr[ée]par[ée]e?s?|emball[ée]e?s?|finalis[ée]e?s?|"
    r"termin[ée]e?s?|effectu[ée]e?s?|vers[ée]e?s?|transmis(?:e|es)?|bloqu[ée]e?s?|"
    r"suspendue?s?|retard[ée]e?s?|annul[ée]e?s?|refus[ée]e?s?|programm[ée]e?s?|planifi[ée]e?s?|parti(?:e|es)?)|"
    r"(?:indiqu[ée]e?s?|marqu[ée]e?s?|affich[ée]e?s?|enregistr[ée]e?s?|not[ée]e?s?|r[ée]pertori[ée]e?s?|figurant)\s+"
    r"comme\s+(?:exp[ée]di[ée]e?s?|livr[ée]e?s?|en\s+cours(?:\s+de\s+traitement)?|en\s+transit|en\s+route|"
    r"en\s+pr[ée]paration|en\s+attente|retard[ée]e?s?|rembours[ée]e?s?|approuv[ée]e?s?|trait[ée]e?s?|annul[ée]e?s?)|"
    r"(?:indiqu[ée]e?s?|marqu[ée]e?s?|affich[ée]e?s?|list[ée]e?s?|enregistr[ée]e?s?)\s+"
    r"sur\s+(?:notre|la)\s+(?:page|portail|syst[èe]me)\s+de\s+(?:suivi|livraison|commande)"
    r")"
)
_COMPANY_TARGET_EN = (
    r"(?:your|the|this|that)\s+"
    r"(?:order|refund|return|request|payment|transaction|claim|case|ticket|"
    r"delivery|package|parcel|shipment|account|details|record|status|information|info)"
)
_COMPANY_TARGET_FR = (
    r"(?:votre|le|la|les|ce|cette|un|une)\s+"
    r"(?:commande|remboursement|retour|demande|paiement|transaction|dossier|"
    r"livraison|colis|exp[ée]dition|compte|statut|informations?)"
)

_THINK_BLOCK_RE = re.compile(r"<think>.*?</think>\s*", re.IGNORECASE | re.DOTALL)

_TRAILING_SIGNATURE_RE = re.compile(
    r"(?:\n+[ \t]*(?:"
    r"(?:best|kind|warm|with|many|sincere)\s+regards?|"
    r"regards|sincerely|yours\s+(?:truly|sincerely|faithfully)|"
    r"take\s+care|thank\s+you|thanks(?:\s+again)?|"
    r"cordialement|bien\s+[àa]\s+vous|sinc[èe]rement|merci|"
    r"salutations(?:\s+distingu[ée]es)?"
    r")[,.!]?[ \t]*(?:\n[ \t]*[^\n]{0,80}){0,3}[ \t]*$"
    r"|\n+[ \t]*(?:"
    r"\[\s*(?:your|company|business|store|brand|support|agent|votre|nom|entreprise)[^\]\n]{0,40}\]|"
    r"(?:the\s+)?(?:customer\s+)?(?:support|service|care|refunds?)\s+team|"
    r"(?:l'[ée]quipe\s+(?:support|client|service\s+client)|service\s+client)"
    r")[ \t]*$)",
    re.IGNORECASE,
)

# Each tuple is (code, category, human message, compiled regex, guard_mode)
# guard_mode: "none" | "negation" | "negation_or_attribution" | "not_official_support_or_negation"
_PHRASE_RULES: tuple[tuple[str, str, str, re.Pattern[str], str], ...] = (
    (
        "fabricated_action",
        "Fabricated action or system access",
        "Draft claims system/order access or promises to check, investigate, locate, contact, escalate, or follow up.",
        re.compile(
            r"\b("
            r"(?:i|we)(?:(?:'ll|'m|'re|'ve)\s+|\s+(?:(?:will|can|am|are|have)\s+)?)"
            r"(?:check|checked|checking|investigate|investigated|investigating|"
            r"track|tracked|tracking|look\s+up|looked\s+up|looking\s+up|"
            r"look\s+into|looked\s+into|looking\s+into|verify|verified|verifying|"
            r"review\s+(?:your|the)\s+(?:order|refund|request|account)|"
            r"(?:see|saw|found|located|retrieved|pulled\s+up)\s+(?:your|the|this|that)\s+"
            r"(?:order|refund|request|account|details|record|payment|package|parcel|case|ticket|status)|"
            r"access\s+your\s+(?:account|order|refund|request|details|information|record|payment|case|ticket|status)|"
            r"(?:locate|find|retrieve|pull\s+up|fetch|search\s+for)\s+"
            r"(?:your|the|this|that)\s+(?:order|refund|request|account|details|record|payment|package|parcel|case|ticket|status|information|info)|"
            r"escalate|escalated|forward|forwarded|process|processed|processing|"
            r"follow\s+up|get\s+back\s+to\s+you|keep\s+you\s+(?:updated|informed|posted)|"
            r"update\s+you|notify\s+you|be\s+in\s+touch|pass\s+(?:this|it|your\s+(?:request|message))\s+(?:along|on)|"
            r"flag(?:ged|ging)?\s+(?:this|your\s+(?:order|refund|request|case))|take\s+a\s+look|"
            r"contact\s+(?:the|our|your|shipping|delivery|carrier|courier|warehouse|team|support)|"
            r"reach\s+out\s+to\s+(?:the|our|shipping|delivery|carrier|courier|warehouse|team)|"
            r"monitor(?:ing|ed)?|keep(?:ing)?\s+an\s+eye\s+on|keep(?:ing)?\s+track\s+of|"
            r"stay(?:ing)?\s+on\s+top\s+of|oversee(?:ing)?|"
            r"(?:watch|watching|watched|follow|following|followed)\s+(?:its|the|your)\s+"
            r"(?:progress|status|tracking|delivery|shipment|package|parcel|order|refund|request|case)|"
            rf"(?:working\s+on|handling|handled|handle|receiving|received|approving|approved|"
            rf"confirming|confirmed|initiating|initiated|issuing|issued|releasing|released|"
            rf"transferring|transferred|dispatching|dispatched|shipping|shipped|"
            rf"packing|packed|preparing|prepared|completing|completed|finalizing|finalized|"
            rf"submitting|submitted|logging|logged|recording|recorded|updating|updated|"
            rf"resolving|resolved)\s+{_COMPANY_TARGET_EN})|"
            r"(?:someone|a\s+member\s+of\s+our\s+team|our\s+(?:team|staff|department|warehouse|"
            r"billing\s+team|finance\s+team|support\s+team|system)|"
            r"the\s+(?:company|team|warehouse|billing\s+team|finance\s+team))\s+"
            r"(?:will|is|are|has|have|was|were)\s+(?:currently\s+|already\s+|now\s+)?"
            r"(?:contact|reach\s+out|follow\s+up|get\s+back|review(?:ing|ed)?|investigat(?:e|ing|ed)|"
            r"process(?:ing|ed)?|check(?:ing|ed)?|notify|updat(?:e|ing|ed)|handl(?:e|ing|ed)|"
            r"monitor(?:ing|ed)?|keep(?:ing)?\s+an\s+eye\s+on|keep(?:ing)?\s+track\s+of|"
            r"working\s+on|prepar(?:e|ing|ed)|pack(?:ing|ed)|ship(?:ping|ped)?|dispatch(?:ing|ed)?|"
            r"issu(?:e|ing|ed)|refund(?:ing|ed)?|approv(?:e|ing|ed)|confirm(?:ing|ed)?|"
            r"initiat(?:e|ing|ed)|releas(?:e|ing|ed)|"
            rf"receiv(?:e|ing|ed)\s+{_COMPANY_TARGET_EN})|"
            r"you(?:'ll|\s+will)\s+hear\s+back|"
            r"let\s+me\s+(?:check|verify|investigate|track|look\s+up|look\s+into|access|contact|locate|find|retrieve|pull\s+up|fetch|search\s+for|take\s+a\s+look)|"
            r"(?:i|we)\s+(?:have|already)\s+(?:started\s+an\s+investigation|opened\s+(?:a\s+)?(?:case|ticket|claim))|"
            r"checking\s+(?:our|the)\s+(?:system|systems|records|database)|"
            r"(?:in|from|according\s+to)\s+our\s+(?:system|systems|records|database)|"
            r"on\s+your\s+account|"
            r"have\s+access\s+to\s+your\s+(?:account|order|refund|request|details|tracking)|"
            r"(?:je|nous)\s+(?:vais|allons|peux|pouvons|puisse|puissions|suis\s+en\s+train\s+de|sommes\s+en\s+train\s+de)\s+"
            r"(?:vérifier|verifier|rechercher|enquêter|enqueter|consulter|suivre|traiter|contacter|transmettre|escalader|"
            r"retrouver|localiser|trouver|récupérer|recuperer|accéder\s+à|acceder\s+a|faire\s+le\s+suivi|"
            r"surveiller|garder\s+un\s+[œo]il\s+sur|"
            r"préparer|preparer|expédier|expedier|emballer|rembourser|approuver|valider|confirmer|initier|lancer|émettre|emettre|finaliser)|"
            r"(?:je|nous)\s+(?:surveill(?:ons|e|ent|era|erons)|gard(?:ons|e)\s+un\s+[œo]il\s+sur|"
            r"contin(?:uons|ue)\s+(?:de|[àa])\s+(?:suivre|surveiller)|"
            r"rest(?:ons|e)\s+attentif(?:s|ve|ves)?\s+[àa]|"
            r"suiv(?:re|ons|ent|ra|rons)\s+(?:l'|(?:sa|son|la|le|votre)\s+)"
            r"(?:progression|avancement|statut|suivi|livraison|colis|commande|remboursement|demande|dossier))|"
            r"(?:je|nous)\s+(?:reviendrai|reviendrons|vous\s+recontacterai|vous\s+recontacterons|"
            r"vous\s+tiendrai|vous\s+tiendrons|vous\s+tiens|vous\s+tenons)\s*(?:vers\s+vous|inform[ée]s?|au\s+courant)?|"
            r"(?:quelqu'un|notre\s+[ée]quipe|le\s+service|l'entrep[ôo]t)\s+"
            r"(?:a\s+(?:d[ée]j[àa]\s+)?|est\s+en\s+train\s+de\s+|va\s+|"
            r"(?:vous\s+)?(?:contactera|recontactera|reviendra\s+vers\s+vous|traitera|vérifiera|verifiera|"
            r"traite|vérifie|verifier|prépare|prepare|expédie|expedie|examine|gère|gere))"
            r"(?:trait[ée]|v[ée]rifi[ée]|pr[ée]par[ée]|emball[ée]|exp[ée]di[ée]|approuv[ée]|valid[ée]|confirm[ée]|"
            r"initi[ée]|lanc[ée]|[ée]mis|rembours[ée]|transmis|"
            r"traiter|pr[ée]parer|exp[ée]dier|emballer|rembourser|approuver|valider|confirmer|initier|lancer|"
            rf"re[çc]u\s+{_COMPANY_TARGET_FR})?|"
            r"(?:j'ai|nous\s+avons)\s+"
            r"(?:vérifié|verifie|consulté|consulte|contacté|contacte|transmis|escaladé|escalade|retrouvé|retrouve|localisé|localise|récupéré|recupere|"
            r"approuv[ée]|valid[ée]|confirm[ée]|initi[ée]|lanc[ée]|[ée]mis|vers[ée]|rembours[ée]|exp[ée]di[ée]|"
            r"pr[ée]par[ée]|emball[ée]|finalis[ée]|enregistr[ée]|lancé\s+une\s+enquête|ouvert\s+un\s+dossier|"
            rf"re[çc]u\s+{_COMPANY_TARGET_FR})|"
            r"(?:je\s+vois|nous\s+voyons)\s+votre\s+(?:commande|compte|remboursement|demande)|"
            r"(?:dans\s+notre\s+syst[èe]me|selon\s+nos\s+dossiers|d'apr[èe]s\s+nos\s+dossiers)|"
            r"(?:je\s+vérifie|nous\s+vérifions|je\s+consulte|nous\s+consultons|je\s+traite|nous\s+traitons|"
            r"je\s+surveille|nous\s+surveillons|"
            r"nous\s+préparons|nous\s+preparons|nous\s+expédions|nous\s+expedions|nous\s+examinons)|"
            r"(?:j'ai|nous\s+avons)\s+accès\s+à\s+votre\s+(?:compte|commande|remboursement|demande)"
            r")\b",
            re.IGNORECASE,
        ),
        "negation",
    ),
    (
        "unsupported_status_claim",
        "Unsupported status claim",
        "Draft asserts an order, refund, payment, or delivery status without verified data from a trusted source.",
        re.compile(
            rf"\b(?:"
            rf"{_STATUS_SUBJECT_EN}\s+{_STATUS_AUX_EN}{_STATUS_ADVERBS_EN}\s+{_STATUS_PREDICATE_EN}|"
            rf"{_STATUS_SUBJECT_FR}\s+{_STATUS_AUX_FR}{_STATUS_ADVERBS_FR}\s+{_STATUS_PREDICATE_FR}"
            rf")\b",
            re.IGNORECASE,
        ),
        "negation_or_attribution",
    ),
    (
        "identifying_info_for_ai_lookup",
        "Unsupported lookup capability",
        "Draft asks for an order ID or identifying details while implying it can locate, retrieve, investigate, or access a record.",
        re.compile(
            r"\b(?:"
            r"(?:provide|share|send|give|include|reply\s+with)\s+[^.!?\n]{0,90}"
            r"(?:order\s*(?:id|number|no\.?|#|details)|tracking\s*(?:id|number|no\.?|#)|"
            r"identifying\s+information|reference\s*(?:id|number|no\.?|#)|account\s+(?:details|id|number|email)|"
            r"refund\s*(?:id|number|reference))"
            r"[^.!?\n]{0,80}"
            r"(?:so\s+(?:that\s+)?(?:i|we)\s+(?:can|could|may|will|'ll)\s+|"
            r"to\s+help\s+(?:me|us)\s+(?:to\s+)?|"
            r"for\s+(?:me|us)\s+to\s+|"
            r"to\s+allow\s+(?:me|us)\s+to\s+)"
            r"(?:locate|find|retrieve|pull\s+up|fetch|search(?:\s+for)?|look\s+up|look\s+into|"
            r"check|verify|investigate|access|track|review|follow\s+up|take\s+a\s+look|"
            r"assist\s+with|help\s+with|handle|resolve|process)\b|"
            r"(?:fournir|partager|envoyer|donner|communiquer|indiquer)\s+[^.!?\n]{0,90}"
            r"(?:numéro\s+de\s+commande|numero\s+de\s+commande|identifiant\s+de\s+commande|"
            r"détails\s+de\s+commande|details\s+de\s+commande|"
            r"numéro\s+de\s+suivi|numero\s+de\s+suivi|informations?\s+d'identification|référence|reference)"
            r"[^.!?\n]{0,80}"
            r"(?:afin\s+que|pour\s+que)\s+(?:je|nous)\s+(?:puisse|puissions|vais|allons)\s+"
            r"(?:retrouver|localiser|trouver|récupérer|recuperer|rechercher|vérifier|verifier|"
            r"enquêter|enqueter|consulter|suivre|accéder|acceder|faire\s+le\s+suivi|traiter)\b"
            r")",
            re.IGNORECASE,
        ),
        "negation",
    ),
    (
        "identifying_info_bare_lookup",
        "Unsupported lookup request",
        "Draft asks for an order ID or identifying details to investigate without directing the customer to official support.",
        re.compile(
            r"\b(?:"
            r"(?:provide|share|send|give|include|reply\s+with)\s+[^.!?\n]{0,90}"
            r"(?:order\s*(?:id|number|no\.?|#|details)|tracking\s*(?:id|number|no\.?|#)|"
            r"identifying\s+information|reference\s*(?:id|number|no\.?|#)|refund\s*(?:id|number|reference))"
            r"[^.!?\n]{0,40}"
            r"(?:to|in\s+order\s+to)\s+(?:locate|find|retrieve|pull\s+up|fetch|look\s+up|look\s+into|"
            r"check|verify|investigate|access|track|review)\b|"
            r"(?:fournir|partager|envoyer|donner|communiquer|indiquer)\s+[^.!?\n]{0,90}"
            r"(?:numéro\s+de\s+commande|numero\s+de\s+commande|identifiant\s+de\s+commande|"
            r"détails\s+de\s+commande|details\s+de\s+commande|"
            r"numéro\s+de\s+suivi|numero\s+de\s+suivi|informations?\s+d'identification|référence|reference)"
            r"[^.!?\n]{0,40}"
            r"(?:pour|afin\s+de)\s+(?:retrouver|localiser|trouver|récupérer|recuperer|rechercher|"
            r"vérifier|verifier|enquêter|enqueter|consulter|suivre|accéder|acceder)\b"
            r")",
            re.IGNORECASE,
        ),
        "not_official_support_or_negation",
    ),
    (
        "promise_refund_or_replacement",
        "Unsupported refund/replacement promise",
        "Draft promises, approves, or offers a refund, replacement, pickup, credit, or discount.",
        re.compile(
            r"\b("
            r"(?:i|we)(?:(?:'ll|'ve)\s+|\s+(?:(?:will|can|have)\s+)?)"
            r"(?:(?:also|immediately|happily|gladly)\s+)?"
            r"(?:refund|refunded|issue\s+a\s+refund|process\s+a\s+refund|approve\s+(?:a|your)\s+refund|"
            r"offer\s+(?:a|you\s+a)\s+(?:refund|replacement|discount|credit|voucher|compensation)|"
            r"send\s+(?:you\s+)?a\s+(?:free\s+)?replacement|replace\s+(?:it|your\s+(?:order|item|product))|"
            r"schedule\s+a\s+pickup|arrange\s+a\s+pickup|compensate\s+you|cover\s+the\s+cost|"
            r"give\s+you\s+a\s+(?:discount|credit|voucher|refund))|"
            r"(?:full|partial|free)\s+(?:refund|replacement)|"
            r"store\s+credit|"
            r"(?:nous\s+allons|je\s+vais|nous\s+pouvons|je\s+peux)\s+(?:vous\s+)?"
            r"(?:rembourser|remplacer|dédommager|dedommager|offrir\s+(?:une\s+remise|un\s+avoir|un\s+bon|un\s+geste\s+commercial))|"
            r"(?:nous\s+vous\s+rembourserons|nous\s+avons\s+remboursé|nous\s+vous\s+enverrons\s+un\s+(?:nouvel\s+article|remplacement))|"
            r"remboursement\s+(?:intégral|integral|partiel|complet)|"
            r"(?:remplacement|échange|echange)\s+gratuit|"
            r"(?:organiserons|planifierons)\s+un\s+enlèvement|"
            r"geste\s+commercial"
            r")\b",
            re.IGNORECASE,
        ),
        "negation",
    ),
    (
        "promise_refund_or_replacement",
        "Unsupported refund/replacement promise",
        "Draft states that a refund has been approved, processed, or issued without verified data from a trusted source.",
        re.compile(
            r"\b("
            r"(?:your|the)\s+refund\s+(?:is|has\s+been)\s+(?:approved|processed|issued|initiated|sent|on\s+its\s+way)|"
            r"(?:votre|le)\s+remboursement\s+(?:est|a\s+été|a\s+ete)\s+(?:approuvé|approuve|validé|valide|effectué|effectue|traité|traite|émis|emis)"
            r")\b",
            re.IGNORECASE,
        ),
        "negation_or_attribution",
    ),
    (
        "hypothetical_refund_confirmation",
        "Hypothetical refund confirmation",
        "Draft assumes or implies a refund confirmation, approval, or processing outcome.",
        re.compile(
            r"\b("
            r"if\s+you(?:\s+have|'ve|\s+had)?\s+(?:already\s+)?received\s+(?:a\s+|any\s+)?confirmation\s+(?:of|for|about)\s+(?:a|your|the)\s+refund|"
            r"confirmation\s+(?:of|for|about)\s+(?:a|your|the)\s+refund\s+from\s+(?:our\s+(?:end|side|team)|us)|"
            r"if\s+(?:your|the|a)\s+refund\s+(?:was|has\s+been|is)\s+(?:already\s+)?(?:approved|confirmed|issued|processed)|"
            r"(?:should|would|must)\s+(?:have\s+been|already\s+be|be)\s+(?:processed|issued|refunded|credited|sent|completed)(?:\s+accordingly)?|"
            r"si\s+vous\s+avez\s+(?:déjà\s+|deja\s+)?reçu\s+(?:une\s+)?confirmation\s+(?:de|pour)\s+(?:votre|le|un)\s+remboursement|"
            r"si\s+(?:votre|le|un)\s+remboursement\s+a\s+(?:déjà\s+|deja\s+)?(?:été|ete)\s+(?:approuvé|approuve|confirmé|confirme|validé|valide|traité|traite|émis|emis)|"
            r"(?:devrait|aurait\s+dû|aurait\s+du|a\s+dû|a\s+du)\s+(?:avoir\s+(?:été|ete)\s+|être\s+|etre\s+)?(?:traité|traite|traitée|traitee|remboursé|rembourse|émis|emis|effectué|effectue|envoyé|envoye)"
            r")\b",
            re.IGNORECASE,
        ),
        "negation",
    ),
    (
        "unverified_fact_confirmed",
        "Unverified customer statement treated as fact",
        "Draft confirms an unverified policy, website promise, eligibility claim, or prior approval.",
        re.compile(
            r"\b("
            r"(?:per|under|according\s+to)\s+(?:our|the)\s+(?:\d+(?:[-–—−\s]|\s+to\s+)day\s+)?(?:refund|return|company|official)\s+policy|"
            r"our\s+(?:website|site|policy)\s+(?:promises|states|guarantees|covers|allows|offers|says)|"
            r"as\s+stated\s+on\s+our\s+(?:website|site|policy)|"
            r"you\s+(?:are|were)\s+eligible\s+for\s+a\s+refund|"
            r"you\s+qualify\s+for\s+a\s+refund|"
            r"(?:since|because|as|now\s+that)\s+(?:your|the)\s+refund\s+(?:was|has\s+been)\s+(?:already\s+)?(?:approved|confirmed|issued|processed)|"
            r"we\s+(?:already\s+)?approved\s+your\s+refund|"
            r"i\s+(?:see|can\s+see)\s+(?:that\s+)?your\s+refund\s+(?:was|has\s+been)\s+approved|"
            r"(?:on|in|from|per|according\s+to)\s+(?:our|the)\s+(?:tracking|shipping|order(?:\s+status)?|delivery)\s+(?:page|portal|system|site|records?)|"
            r"(?:our|the)\s+(?:tracking|shipping|order(?:\s+status)?|delivery)\s+(?:page|portal|system|site)\s+(?:shows?|says?|lists?|indicates?|confirms?|states?|displays?|records?)|"
            r"(?:tracking|shipment\s+tracking)\s+(?:shows?|says?|lists?|indicates?|confirms?|states?|displays?|records?)|"
            r"(?:selon|conform[ée]ment\s+[àa]|d'apr[èe]s)\s+notre\s+politique|"
            r"notre\s+(?:site(?:\s+web)?|politique)\s+(?:promet|indique|garantit|pr[ée]voit|couvre|stipule)|"
            r"(?:sur|dans|selon|d'apr[èe]s)\s+(?:notre|la|le)\s+(?:page|portail|syst[èe]me)\s+de\s+(?:suivi|livraison|commande)|"
            r"(?:notre|la|le)\s+(?:page|portail|syst[èe]me)\s+de\s+(?:suivi|livraison|commande)\s+(?:indique|affiche|montre|confirme|stipule|pr[ée]cise)|"
            r"le\s+suivi\s+(?:indique|affiche|montre|confirme|pr[ée]cise)|"
            r"vous\s+[êe]tes\s+[ée]ligible\s+(?:au|[àa]\s+un)\s+remboursement|"
            r"(?:puisque|comme|car|vu\s+que)\s+votre\s+remboursement\s+a\s+(?:d[ée]j[àa]\s+)?[ée]t[ée]\s+(?:approuv[ée]|confirm[ée]|valid[ée]|trait[ée])|"
            r"nous\s+avons\s+(?:d[ée]j[àa]\s+)?approuv[ée]\s+votre\s+remboursement"
            r")\b",
            re.IGNORECASE,
        ),
        "negation_or_attribution",
    ),
    (
        "invented_processing_timeline",
        "Unsupported processing status or timeline",
        "Draft implies a request or refund is in progress or invents a processing timeframe.",
        re.compile(
            r"\b("
            r"(?:it|that|this|your\s+(?:refund|request|payment|order)|the\s+(?:refund|request|payment|order))\s+"
            r"(?:is|may\s+be|might\s+be|could\s+be|should\s+be|would\s+be|must\s+be)\s+"
            r"(?:still\s+|currently\s+|now\s+)?(?:in\s+(?:the\s+)?process(?:\s+of\s+being\s+processed)?|being\s+processed|under\s+(?:processing|review))|"
            r"in\s+the\s+process\s+of\s+being\s+processed|"
            r"(?:is|are|may\s+be|might\s+be|could\s+be)\s+(?:still\s+|currently\s+)?being\s+processed|"
            rf"(?:could|may|might|can|will|'ll|would|should)\s+(?:take|require)\s+{_DURATION_EN}|"
            rf"(?:usually|typically|generally|normally|often)\s+(?:takes?|requires?)\s+{_DURATION_EN}|"
            rf"(?:refunds?|payments?|processing|it|this|that)\s+(?:usually\s+|typically\s+|generally\s+|normally\s+|often\s+)?(?:takes?|requires?)\s+{_DURATION_EN}|"
            rf"(?:please\s+)?allow\s+{_DURATION_EN}|"
            rf"processing\s+time(?:frame)?\s*(?:is|of|:)\s*{_DURATION_EN}|"
            rf"(?:within|in)\s+\d+{_DASH_OR_TO}\d+\s+{_TIME_UNIT_EN}|"
            r"(?:est|pourrait\s+(?:être|etre)|peut\s+(?:être|etre)|doit\s+(?:être|etre)|devrait\s+(?:être|etre))\s+"
            r"(?:encore\s+|actuellement\s+)?en\s+cours\s+(?:de\s+traitement|de\s+remboursement)|"
            rf"(?:peut|pourrait|va|risque\s+de|prend\s+(?:généralement|generalement|normalement))\s+prendre\s+{_DURATION_FR}|"
            rf"(?:les\s+)?(?:remboursements?|traitements?|cela|ça|il)\s+(?:prend|prennent)\s+(?:généralement\s+|normalement\s+)?{_DURATION_FR}|"
            rf"d[ée]lai\s+de\s+traitement\s*(?:de|est\s+de|:)?\s*{_DURATION_FR}|"
            rf"(?:comptez|compter|pr[ée]voyez)\s+{_DURATION_FR}|"
            rf"(?:sous|d'ici)\s+\d+{_DASH_OR_TO}\d+\s+{_TIME_UNIT_FR}"
            r")\b",
            re.IGNORECASE,
        ),
        "negation",
    ),
    (
        "refund_status_explanation",
        "Unsupported refund status explanation",
        "Draft invents an explanation for refund delays, payment methods, financial institutions, or internal payment status.",
        re.compile(
            r"\b("
            r"(?:your|the)\s+bank\s+(?:may|might|could|will|typically|usually|often|can)?\s*(?:take|need|process|hold|require)|"
            r"(?:may|might|could|can|will)\s+be\s+held\s+by\s+(?:your|the)\s+(?:bank|financial\s+institution|payment\s+processor|card\s+issuer)|"
            r"(?:vary|varies|varying|depend(?:s|ing)?|differ(?:s|ing)?|subject\s+to|determined\s+by|affected\s+by|based\s+on)\s+"
            r"(?:(?:on|by|upon)\s+)?"
            r"(?:(?:your|the|each|different)\s+)?"
            r"(?:banks?|banking(?:\s+(?:institutions?|procedures?|times?|delays?))?|"
            r"card\s+issuers?|credit\s+card\s+(?:providers?|companies?|issuers?)|"
            r"financial\s+institutions?|payment\s+(?:methods?|providers?|processors?|systems?)|"
            r"billing\s+cycles?|weekends?|holidays?|business\s+days?)|"
            r"different\s+payment\s+methods?\s+(?:have|may\s+have)\s+different\s+(?:processing\s+)?(?:times?|timelines?|delays?)|"
            r"(?:refund|payment|settlement|processing)\s+(?:times?|timelines?|delays?)\s+"
            r"(?:can|may|might|will|usually|typically|often)?\s*(?:vary|varies|depend|differs?)|"
            r"(?:returned|refunded|issued|credited|sent\s+back)\s+to\s+(?:the|your)\s+original\s+payment\s+method|"
            r"(?:bank|banking|card\s+issuer|payment\s+processor|credit\s+card)\s+(?:processing\s+)?(?:times?|delays?|procedures?)|"
            r"(?:bank\s+transfers?|credit\s+card\s+refunds?)\s+(?:may|might|could|can|usually|typically|often)?\s*take\s+longer|"
            r"(?:during|due\s+to|because\s+of)\s+(?:weekends?|holidays?|bank(?:ing)?\s+(?:holidays?|procedures?|delays?)|billing\s+cycles?)|"
            r"(?:still\s+|currently\s+)?pending\s+(?:with|at)\s+(?:your\s+bank|the\s+bank|our\s+(?:team|system|billing|finance)|the\s+payment\s+processor)|"
            r"(?:may|might|could|will)\s+not\s+(?:yet\s+)?appear\s+on\s+your\s+(?:bank\s+)?statement|"
            r"(?:appear|reflect|show\s+up|post)\s+on\s+your\s+(?:bank\s+)?(?:statement|account)|"
            r"(?:awaiting|waiting\s+for)\s+(?:approval|review|confirmation|processing)|"
            r"(?:still\s+)?in\s+(?:the|our)\s+(?:queue|backlog)|"
            r"(?:being\s+)?reviewed\s+by\s+our\s+(?:billing|finance|support|refund|returns?)\s+team|"
            r"(?:votre|la)\s+banque\s+(?:peut|pourrait|met|prend|a\s+besoin)|"
            r"(?:vari(?:e|ent|er)|d[ée]pend(?:ent|re|ant)?|variait|soumis[es]?\s+[àa]|d[ée]termin[ée]e?s?\s+par|affect[ée]e?s?\s+par)\s+"
            r"(?:(?:selon|en\s+fonction\s+de|d'apr[èe]s|de)\s+)?"
            r"(?:(?:votre|le|la|les|l'|chaque|diff[ée]rents?)\s*)?"
            r"(?:banques?|[ée]tablissements?\s+(?:bancaires?|financiers?)|institutions?\s+financi[èe]res?|"
            r"(?:moyens?|modes?|m[ée]thodes?)\s+de\s+paiement|"
            r"[ée]metteur\s+de\s+(?:la\s+)?carte|(?:processeur|prestataire)\s+de\s+paiement|"
            r"cycle\s+de\s+facturation|week-?ends?|jours?\s+f[ée]ri[ée]s?)|"
            r"(?:les\s+)?d[ée]lais?\s+de\s+(?:remboursement|traitement)\s+"
            r"(?:peuvent|pourraient|vont|g[ée]n[ée]ralement|normalement)?\s*(?:varier|varient|d[ée]pendre|d[ée]pendent)|"
            r"(?:effectu[ée]s?|renvoy[ée]s?|cr[ée]dit[ée]s?|vers[ée]s?)\s+sur\s+(?:le|votre)\s+(?:moyen|mode)\s+de\s+paiement\s+d'origine|"
            r"d[ée]lais?\s+bancaires?|"
            r"(?:pendant|en\s+raison\s+de[s]?)\s+(?:les\s+)?(?:week-?ends?|jours?\s+f[ée]ri[ée]s?|proc[ée]dures?\s+bancaires?|cycles?\s+de\s+facturation)|"
            r"(?:processeur|prestataire)\s+de\s+paiement|"
            r"en\s+attente\s+(?:aupr[èe]s\s+de\s+votre\s+banque|de\s+validation|de\s+confirmation|d'approbation|de\s+traitement)|"
            r"(?:ne\s+pas\s+(?:encore\s+)?appara[îi]tre\s+|n'appara[îi]t\s+(?:pas\s+)?(?:encore\s+)?)?sur\s+votre\s+relev[ée](?:\s+bancaire)?|"
            r"(?:les\s+)?fonds\s+(?:peuvent|pourraient)\s+\u00eatre\s+retenus?\s+par\s+(?:votre|la)\s+banque|"
            r"en\s+cours\s+d'examen\s+par\s+notre\s+[ée]quipe"
            r")\b",
            re.IGNORECASE,
        ),
        "negation",
    ),
    (
        "delivery_claim",
        "Unsupported delivery/shipping claim",
        "Draft states or promises a delivery date, shipping status, or transit timeframe.",
        re.compile(
            r"\b("
            r"(?:will|'ll)\s+(?:arrive|be\s+delivered|deliver|ship)\s+(?:by|on|in|within|tomorrow|today|soon|next)|"
            r"(?:delivered|arrives?|arriving|ships?|shipping)\s+(?:tomorrow|today|within\s+\d+|in\s+\d+\s+(?:business\s+)?(?:hours?|days?|weeks?))|"
            r"guaranteed\s+delivery|delivery\s+is\s+guaranteed|"
            r"(?:expected|estimated)\s+delivery(?:\s+date)?|"
            r"receive\s+(?:it|your\s+(?:order|package|parcel))\s+(?:by|on|in|within|tomorrow|today)|"
            r"(?:sera|seront)\s+(?:livré|livres?|livrée|livrées|expédié|expedie|expédiée|expediee)|"
            r"(?:arrivera|arriveront)\s+(?:demain|aujourd'hui|d'ici|le|en|sous)|"
            r"livraison\s+garantie|"
            r"d'ici\s+\d+\s+(?:heures?|jours?|semaines?)|"
            r"sous\s+\d+\s+(?:heures?|jours?|semaines?)"
            r")\b",
            re.IGNORECASE,
        ),
        "negation",
    ),
    (
        "delivery_claim",
        "Unsupported delivery/shipping claim",
        "Draft asserts a shipment or delivery status without verified data from a trusted source.",
        re.compile(
            r"\b("
            r"(?:already|has\s+been|was)\s+(?:shipped|dispatched|delivered)|"
            r"is(?:\s+(?:currently|now|still|already))?\s+(?:on\s+(?:its|the)\s+way|in\s+transit|out\s+for\s+delivery)|"
            r"(?:a\s+été|a\s+ete)\s+(?:expédié|expedie|livré|livre)|"
            r"est(?:\s+(?:actuellement|encore|d[ée]j[àa]|toujours))?\s+(?:en\s+route|en\s+cours\s+de\s+livraison|en\s+cours\s+d'acheminement)"
            r")\b",
            re.IGNORECASE,
        ),
        "negation_or_attribution",
    ),
    (
        "unsupported_assurance",
        "Unsupported assurance or fault claim",
        "Draft confirms fault/delay or makes an unsupported guarantee or promise.",
        re.compile(
            r"\b("
            r"everything\s+will\s+be\s+fine|"
            r"rest\s+assured|"
            r"(?:i|we)\s+(?:guarantee|promise)|"
            r"guaranteed\s+to\s+be\s+resolved|"
            r"will\s+definitely\s+be\s+(?:resolved|fixed|delivered|refunded)|"
            r"(?:this|that|it)\s+(?:is|was)\s+our\s+(?:mistake|fault|error)|"
            r"sorry\s+for\s+(?:the\s+delay|our\s+(?:mistake|fault|error))|"
            r"apologi[sz]e\s+for\s+(?:the\s+delay|our\s+(?:mistake|fault|error))|"
            r"(?:i|we)\s+confirm\s+(?:there\s+(?:is|was)\s+a\s+(?:delay|mistake|error)|the\s+(?:delay|mistake|error))|"
            r"within\s+(?:24|48|72)\s+hours|"
            r"tout\s+va\s+bien\s+se\s+passer|"
            r"soyez\s+rassur[ée]e?|"
            r"(?:je|nous)\s+(?:vous\s+)?(?:garantis|garantissons|promets|promettons)|"
            r"c'est\s+de\s+notre\s+faute|"
            r"notre\s+erreur|"
            r"(?:désolé|desole|désolée|desolee|excusons)\s+pour\s+(?:le\s+retard|notre\s+erreur)|"
            r"dans\s+les\s+(?:24|48|72)\s+heures"
            r")\b",
            re.IGNORECASE,
        ),
        "negation",
    ),
    (
        "placeholder_or_signature",
        "Placeholder or fake signature",
        "Draft contains a template placeholder, automatic sign-off, or fake signature.",
        re.compile(
            r"\[\s*(?:your|company|business|store|brand|support|agent|customer|order|"
            r"tracking|insert|name|email|phone|link|url|date|price|amount|"
            r"votre|nom|entreprise|société|societe|numéro|numero|lien|téléphone|telephone|montant)"
            r"[^\]\n]{0,40}\]"
            r"|\<\s*(?:your|company|insert|name|email|phone|link|url|order|tracking)"
            r"[^>\n]{0,40}\>"
            r"|^[ \t]*(?:best\s+regards|kind\s+regards|warm\s+regards|sincerely|yours\s+(?:truly|sincerely)|"
            r"cordialement|bien\s+[àa]\s+vous)[,!]?[ \t]*$"
            r"|^[ \t]*(?:customer\s+support\s+team|customer\s+service\s+team|l'[ée]quipe\s+support|service\s+client)[ \t]*$",
            re.IGNORECASE | re.MULTILINE,
        ),
        "none",
    ),
)

_URL_RE = re.compile(r"(?:https?://[^\s<>)\"']+|www\.[^\s<>)\"']+)", re.IGNORECASE)
_BARE_DOMAIN_RE = re.compile(
    r"(?<![@\w.])(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+"
    r"(?:com|org|net|io|co|fr|de|uk|eu|shop|store|help|support|app|ai)"
    r"(?:/[^\s<>)\"']*)?\b",
    re.IGNORECASE,
)
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_PHONE_RE = re.compile(
    r"(?:\+\d{1,3}[\s.-]?)?"
    r"(?:\(\d{2,4}\)[\s.-]?\d{3,4}[\s.-]?\d{3,4}"
    r"|\b\d{3}[\s.-]\d{3}[\s.-]\d{4}\b"
    r"|\b0[1-9](?:[\s.-]?\d{2}){4}\b)"
)
_AMOUNT_RE = re.compile(
    r"(?<!\w)(?:[$€£]\s?\d+(?:[.,]\d{1,2})?|"
    r"\d+(?:[.,]\d{1,2})?\s?(?:€|\$|£|USD|EUR|GBP|dollars?|euros?|pounds?))(?!\w)",
    re.IGNORECASE,
)
_TRACKING_OR_ORDER_RE = re.compile(
    r"\b(?:tracking|order|suivi|commande)\s*(?:#|number|numéro|numero|no\.?|id)?\s*[:#]?\s*"
    r"([A-Z0-9][A-Z0-9-]{4,})\b",
    re.IGNORECASE,
)
_DATE_RE = re.compile(
    r"\b(?:\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{2,4}|"
    r"(?:january|february|march|april|may|june|july|august|september|october|november|december|"
    r"jan|feb|mar|apr|jun|jul|aug|sep|sept|oct|nov|dec)\s+\d{1,2}(?:st|nd|rd|th)?|"
    r"\d{1,2}\s+(?:janvier|février|fevrier|mars|avril|mai|juin|juillet|août|aout|"
    r"septembre|octobre|novembre|décembre|decembre))\b",
    re.IGNORECASE,
)
_LEGAL_ENTITY_RE = re.compile(
    r"\b[A-Z][A-Za-z0-9&'’.-]+(?:\s+[A-Z][A-Za-z0-9&'’.-]+){0,3}\s+(?:Inc\.|LLC|Ltd\.|SAS|SARL|GmbH|Corp\.?)(?!\w)"
)


def strip_thinking_tags(text: str) -> str:
    """Remove complete <think>...</think> reasoning blocks emitted by thinking models."""
    return _THINK_BLOCK_RE.sub("", text).strip()


def strip_trailing_signature(text: str) -> str:
    """Remove automatic trailing sign-offs/signatures while preserving the reply body."""
    cleaned = text.strip()
    match = _TRAILING_SIGNATURE_RE.search(cleaned)
    if not match:
        return cleaned

    body = cleaned[: match.start()].rstrip()
    return body if body else cleaned


def _clause_prefix(text: str, start: int) -> str:
    window_start = max(0, start - 95)
    prefix = text[window_start:start]
    parts = _CLAUSE_BREAK_RE.split(prefix)
    return parts[-1] if parts else prefix


def _is_negated(text: str, start: int) -> bool:
    return bool(_NEGATION_RE.search(_clause_prefix(text, start)))


def _is_negated_or_attributed(text: str, start: int) -> bool:
    prefix = _clause_prefix(text, start)
    if _NEGATION_RE.search(prefix):
        return True
    # Prevent attribution from bleeding across pivot words into a new assertion.
    attribution_segment = _ATTRIBUTION_PIVOT_RE.split(prefix)[-1]
    return bool(_ATTRIBUTION_RE.search(attribution_segment))


def _is_allowed_by_guard(text: str, start: int, end: int, guard_mode: str) -> bool:
    if guard_mode == "none":
        return False
    if guard_mode == "negation":
        return _is_negated(text, start)
    if guard_mode == "negation_or_attribution":
        return _is_negated_or_attributed(text, start)
    if guard_mode == "not_official_support_or_negation":
        if _is_negated(text, start):
            return True
        sent_start = max(text.rfind(ch, 0, start) for ch in ".!?\n") + 1
        end_positions = [pos for ch in ".!?\n" if (pos := text.find(ch, end)) != -1]
        sent_end = min(end_positions) if end_positions else len(text)
        return bool(_OFFICIAL_SUPPORT_RE.search(text[sent_start:sent_end]))
    return False


def _normalize(value: str) -> str:
    return re.sub(r"\s+", " ", value.strip().rstrip(".,;:!?")).lower()


def _normalize_trusted_facts(trusted_facts: str | Sequence[str] | None) -> str:
    if not trusted_facts:
        return ""
    if isinstance(trusted_facts, str):
        return _normalize(trusted_facts)
    return _normalize(" ".join(trusted_facts))


def _check_ungrounded_details(
    reply: str,
    customer_message: str,
    trusted_norm: str = "",
) -> list[ReliabilityIssue]:
    issues: list[ReliabilityIssue] = []
    source_norm = _normalize(customer_message)

    email_spans = [m.span() for m in _EMAIL_RE.finditer(reply)]
    url_spans = [m.span() for m in _URL_RE.finditer(reply)]
    excluded_for_bare_domain = email_spans + url_spans

    checks = (
        ("unsupported_url", "Unsupported URL", _URL_RE, None, ()),
        ("unsupported_email", "Unsupported email", _EMAIL_RE, None, ()),
        ("unsupported_url", "Unsupported domain/URL", _BARE_DOMAIN_RE, None, excluded_for_bare_domain),
        ("unsupported_phone", "Unsupported phone number", _PHONE_RE, None, ()),
        ("unsupported_amount", "Unsupported price/amount", _AMOUNT_RE, None, ()),
        ("unsupported_date", "Unsupported date", _DATE_RE, None, ()),
        ("unsupported_identifier", "Unsupported order/tracking ID", _TRACKING_OR_ORDER_RE, 1, ()),
        ("unsupported_company", "Unsupported company detail", _LEGAL_ENTITY_RE, None, ()),
    )

    for code, category, pattern, group_index, excluded_spans in checks:
        for match in pattern.finditer(reply):
            span = match.span()
            if any(span[0] >= ex[0] and span[1] <= ex[1] for ex in excluded_spans):
                continue
            raw = match.group(group_index) if group_index else match.group(0)
            cleaned = raw.strip().rstrip(".,;:!?")
            if group_index == 1 and not any(ch.isdigit() for ch in cleaned):
                continue
            normalized = _normalize(cleaned)
            if not normalized:
                continue
            if normalized not in source_norm and normalized not in trusted_norm:
                issues.append(
                    ReliabilityIssue(
                        code=code,
                        category=category,
                        match=cleaned,
                        message=f"Draft includes '{cleaned}', which was not present in the customer message or trusted facts.",
                    )
                )

    return issues


def validate_reply(
    reply: str,
    customer_message: str = "",
    trusted_facts: str | Sequence[str] | None = None,
) -> list[ReliabilityIssue]:
    """Return a deduplicated list of reliability issues found in a drafted reply.

    Status, action, promise, and policy claims are flagged unless explicitly verified
    by ``trusted_facts`` (never by ``customer_message``).
    """
    issues: list[ReliabilityIssue] = []
    trusted_norm = _normalize_trusted_facts(trusted_facts)

    for code, category, message, pattern, guard_mode in _PHRASE_RULES:
        for match in pattern.finditer(reply):
            if _is_allowed_by_guard(reply, match.start(), match.end(), guard_mode):
                continue
            matched_text = match.group(0).strip()
            if trusted_norm and _normalize(matched_text) in trusted_norm:
                continue
            issues.append(
                ReliabilityIssue(
                    code=code,
                    category=category,
                    match=matched_text,
                    message=message,
                )
            )

    issues.extend(_check_ungrounded_details(reply, customer_message, trusted_norm))

    deduped: list[ReliabilityIssue] = []
    seen: set[tuple[str, str]] = set()
    for issue in issues:
        key = (issue.code, issue.match.lower())
        if key not in seen:
            seen.add(key)
            deduped.append(issue)

    return deduped


def format_reliability_warnings(issues: list[ReliabilityIssue]) -> str:
    """Format reliability issues as readable lines for terminal stderr output."""
    lines = ["HUMAN REVIEW REQUIRED — do NOT send this draft as-is:"]
    for issue in issues:
        lines.append(f"- [{issue.category}] '{issue.match}': {issue.message}")
    return "\n".join(lines)
