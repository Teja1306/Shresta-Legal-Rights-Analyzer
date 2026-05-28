from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import re
import json
from typing import List, Dict, Any

app = FastAPI(title="Legal Analysis API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# LEGAL THESAURUS  (layman phrase → legal term)
# ─────────────────────────────────────────────
LEGAL_THESAURUS: Dict[str, str] = {
    # Arrest / Detention
    "arrested without proof": "arbitrary arrest",
    "arrested without reason": "arbitrary arrest",
    "arrested without evidence": "arbitrary arrest",
    "arrested without warrant": "unlawful arrest",
    "taken into custody illegally": "unlawful arrest",
    "detained without reason": "unlawful detention",
    "detained illegally": "unlawful detention",
    "kept in jail without trial": "illegal detention",
    "locked up without charge": "illegal detention",
    "held without bail": "denial of bail",
    "not given bail": "denial of bail",
    "bail denied": "denial of bail",
    "kept in custody for long time": "prolonged detention",

    # Police Brutality / Torture
    "beaten by police": "police brutality",
    "police beat me up": "police brutality",
    "tortured by police": "custodial torture",
    "hurt in police custody": "custodial torture",
    "mistreated in custody": "custodial torture",
    "third degree by police": "custodial torture",
    "forced to confess": "coerced confession",
    "confession under pressure": "coerced confession",
    "signed statement forcefully": "coerced confession",

    # Right to Speech / Expression
    "not allowed to speak": "restriction on freedom of speech",
    "stopped from speaking": "restriction on freedom of speech",
    "banned from expressing opinion": "restriction on freedom of expression",
    "silenced by government": "restriction on freedom of speech",
    "press freedom violated": "restriction on freedom of press",
    "newspaper banned": "restriction on freedom of press",
    "social media banned": "internet shutdown",
    "internet shut down": "internet shutdown",

    # Right to Life / Privacy
    "right to life violated": "violation of right to life",
    "killed by police": "extra judicial killing",
    "encounter killing": "extra judicial killing",
    "fake encounter": "extra judicial killing",
    "privacy invaded": "violation of right to privacy",
    "home searched without warrant": "illegal search and seizure",
    "phone tapped illegally": "illegal surveillance",
    "private data leaked": "violation of right to privacy",
    "stalked by police": "illegal surveillance",

    # Discrimination
    "discriminated based on religion": "religious discrimination",
    "treated differently due to religion": "religious discrimination",
    "discriminated based on caste": "caste discrimination",
    "untouchability practiced": "untouchability",
    "treated as untouchable": "untouchability",
    "discriminated based on gender": "gender discrimination",
    "women treated unfairly": "gender discrimination",
    "discriminated at workplace": "workplace discrimination",

    # Right to Education / Child Rights
    "child not allowed to study": "denial of right to education",
    "school refused admission": "denial of right to education",
    "child labor": "child labour",
    "child made to work": "child labour",
    "child forced to work": "child labour",
    "minor employed": "child labour",

    # Property / Housing
    "forcefully removed from house": "forcible eviction",
    "property taken illegally": "illegal acquisition of property",
    "land grabbed": "illegal land acquisition",
    "house demolished illegally": "illegal demolition",
    "property destroyed by authorities": "illegal demolition",

    # Assault / Crime
    "hit by someone": "assault",
    "physically attacked": "assault",
    "threatened with violence": "criminal intimidation",
    "threatened to be killed": "criminal intimidation",
    "threatened with weapon": "criminal intimidation",
    "stabbed": "grievous hurt",
    "shot at": "attempt to murder",
    "attempted to kill": "attempt to murder",
    "acid thrown": "acid attack",
    "acid attack": "acid attack",

    # Sexual Offenses
    "sexually harassed": "sexual harassment",
    "molested": "molestation",
    "raped": "rape",
    "sexual assault": "sexual assault",
    "eve teasing": "eve teasing",
    "outraged modesty": "outrage of modesty",

    # Fraud / Theft
    "money stolen": "theft",
    "robbed": "robbery",
    "looted": "dacoity",
    "cheated out of money": "cheating",
    "fraud committed": "cheating and fraud",
    "fake documents used": "forgery",
    "forged signature": "forgery",
    "fake certificate": "forgery",
    "bribed official": "bribery",
    "demanded bribe": "corruption",

    # Domestic Violence
    "husband beats wife": "domestic violence",
    "wife beaten at home": "domestic violence",
    "dowry harassment": "dowry harassment",
    "dowry demanded": "dowry demand",
    "mentally harassed for dowry": "dowry harassment",

    # Defamation
    "reputation damaged": "defamation",
    "false statements made publicly": "defamation",
    "character assassination": "defamation",
    "fake news spread about me": "defamation",

    # Environmental Rights
    "factory polluting river": "environmental pollution",
    "air polluted by factory": "environmental pollution",
    "noise pollution by factory": "noise pollution",
    "toxic waste dumped": "hazardous waste disposal",
}

# ─────────────────────────────────────────────
# LAW MAPPING  (legal term → Articles + IPC)
# ─────────────────────────────────────────────
LAW_MAPPING: Dict[str, Dict] = {
    "arbitrary arrest": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Personal Liberty",
             "description": "No person shall be deprived of his life or personal liberty except according to procedure established by law."},
            {"article": "Article 22", "title": "Protection against Arrest and Detention",
             "description": "Every arrested person has the right to be informed of grounds of arrest and consult a legal practitioner."}
        ],
        "ipc_sections": [
            {"section": "Section 340 IPC", "title": "Wrongful Confinement",
             "description": "Whoever wrongfully restrains any person in such a manner as to prevent that person from proceeding beyond certain circumscribing limits."},
            {"section": "Section 341 IPC", "title": "Punishment for Wrongful Restraint",
             "description": "Whoever wrongfully restrains any person shall be punished with simple imprisonment for a term which may extend to one month."}
        ]
    },
    "unlawful arrest": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Personal Liberty",
             "description": "Protection against unlawful deprivation of personal liberty."},
            {"article": "Article 22(1)", "title": "Right to be Informed of Grounds",
             "description": "No person who is arrested shall be detained in custody without being informed of the grounds of arrest."}
        ],
        "ipc_sections": [
            {"section": "Section 342 IPC", "title": "Punishment for Wrongful Confinement",
             "description": "Whoever wrongfully confines any person shall be punished with imprisonment of either description for a term which may extend to one year."},
            {"section": "Section 220 IPC", "title": "Commitment by Person Having Authority",
             "description": "Whoever, being in a position to commit persons for trial or confinement, corruptly or maliciously commits any person for trial or to confinement."}
        ]
    },
    "unlawful detention": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Personal Liberty",
             "description": "Protection of life and personal liberty from arbitrary state action."},
            {"article": "Article 22(2)", "title": "Produced before Magistrate within 24 hours",
             "description": "Every person arrested shall be produced before the nearest magistrate within 24 hours."}
        ],
        "ipc_sections": [
            {"section": "Section 340 IPC", "title": "Wrongful Confinement",
             "description": "Wrongful restraint preventing person from proceeding beyond circumscribing limits."},
            {"section": "Section 344 IPC", "title": "Wrongful Confinement for 10+ Days",
             "description": "Whoever wrongfully confines any person for ten or more days shall be punished with imprisonment extending to three years."}
        ]
    },
    "illegal detention": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Personal Liberty",
             "description": "No person shall be deprived of his life or personal liberty except according to procedure established by law."},
            {"article": "Article 22", "title": "Protection Against Arbitrary Detention",
             "description": "Safeguards against arrest and detention without following due process."}
        ],
        "ipc_sections": [
            {"section": "Section 342 IPC", "title": "Wrongful Confinement",
             "description": "Punishment for illegal confinement or custody of a person."},
            {"section": "Section 348 IPC", "title": "Wrongful Confinement to Extort Confession",
             "description": "Whoever wrongfully confines any person for purpose of extorting any confession or information may be punished up to 3 years."}
        ]
    },
    "denial of bail": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Personal Liberty",
             "description": "Bail denial without just cause violates personal liberty under Article 21."},
            {"article": "Article 22(1)", "title": "Right to Legal Representation",
             "description": "Every arrested person has the right to consult a legal practitioner of their choice."}
        ],
        "ipc_sections": [
            {"section": "Section 436 CrPC", "title": "Bail in Bailable Offences",
             "description": "In bailable offences, the accused has a right to be released on bail."},
            {"section": "Section 437 CrPC", "title": "Bail in Non-Bailable Offences",
             "description": "Court may grant bail even in non-bailable offences under specified conditions."}
        ]
    },
    "police brutality": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Dignity",
             "description": "Right to live with dignity; police brutality violates this fundamental right."},
            {"article": "Article 20(3)", "title": "Protection Against Self-Incrimination",
             "description": "No person accused of any offence shall be compelled to be a witness against himself."}
        ],
        "ipc_sections": [
            {"section": "Section 323 IPC", "title": "Voluntarily Causing Hurt",
             "description": "Whoever voluntarily causes hurt to another shall be punished with imprisonment up to one year."},
            {"section": "Section 325 IPC", "title": "Grievous Hurt",
             "description": "Whoever voluntarily causes grievous hurt shall be punished with imprisonment up to seven years."},
            {"section": "Section 330 IPC", "title": "Hurt to Extort Confession",
             "description": "Whoever voluntarily causes hurt to extort confession or information shall be punished up to seven years."}
        ]
    },
    "custodial torture": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right Against Torture",
             "description": "Custodial torture violates the right to life and dignity under Article 21."},
            {"article": "Article 20(3)", "title": "Right Against Self-Incrimination",
             "description": "Accused cannot be compelled to be a witness against himself — applies to forced confessions."}
        ],
        "ipc_sections": [
            {"section": "Section 330 IPC", "title": "Hurt to Extort Confession",
             "description": "Police officer causing hurt to extract information or confession is liable under this section."},
            {"section": "Section 331 IPC", "title": "Grievous Hurt to Extort Confession",
             "description": "Grievous hurt caused for extorting confession, punishable with imprisonment up to ten years."},
            {"section": "Section 348 IPC", "title": "Wrongful Confinement to Extort Confession",
             "description": "Wrongfully confining a person to force a confession is punishable under this provision."}
        ]
    },
    "coerced confession": {
        "constitutional_articles": [
            {"article": "Article 20(3)", "title": "Right Against Self-Incrimination",
             "description": "No person accused of an offence shall be compelled to be a witness against himself."}
        ],
        "ipc_sections": [
            {"section": "Section 330 IPC", "title": "Hurt to Extort Confession",
             "description": "Causing hurt to extort confession is a punishable offence."},
            {"section": "Section 25 Indian Evidence Act", "title": "Confession to Police Officer",
             "description": "No confession made to a police officer shall be proved against the accused."}
        ]
    },
    "restriction on freedom of speech": {
        "constitutional_articles": [
            {"article": "Article 19(1)(a)", "title": "Freedom of Speech and Expression",
             "description": "All citizens shall have the right to freedom of speech and expression."},
            {"article": "Article 19(2)", "title": "Reasonable Restrictions",
             "description": "Restrictions can only be imposed on reasonable grounds specified by law."}
        ],
        "ipc_sections": [
            {"section": "Section 124A IPC", "title": "Sedition",
             "description": "Whoever brings hatred or contempt towards the government is liable — often misused to silence critics."},
            {"section": "Section 66A IT Act (struck down)", "title": "Online Speech",
             "description": "Section 66A was struck down by Supreme Court in Shreya Singhal case for violating Article 19(1)(a)."}
        ]
    },
    "restriction on freedom of expression": {
        "constitutional_articles": [
            {"article": "Article 19(1)(a)", "title": "Freedom of Speech and Expression",
             "description": "Right to freely express opinions and ideas."},
        ],
        "ipc_sections": [
            {"section": "Section 295A IPC", "title": "Deliberate Acts to Outrage Religious Feelings",
             "description": "Deliberate and malicious acts intended to outrage religious feelings of any class."}
        ]
    },
    "restriction on freedom of press": {
        "constitutional_articles": [
            {"article": "Article 19(1)(a)", "title": "Freedom of Press",
             "description": "Freedom of press is implied within freedom of speech and expression."}
        ],
        "ipc_sections": [
            {"section": "Section 124A IPC", "title": "Sedition (misuse against press)",
             "description": "Sedition laws have been misused to curb press freedom."}
        ]
    },
    "internet shutdown": {
        "constitutional_articles": [
            {"article": "Article 19(1)(a)", "title": "Freedom of Speech via Internet",
             "description": "Supreme Court ruled that internet access is part of freedom of speech — Anuradha Bhasin v. Union of India."},
            {"article": "Article 19(1)(g)", "title": "Freedom of Trade via Internet",
             "description": "Internet shutdowns affect right to practise any profession or trade."}
        ],
        "ipc_sections": [
            {"section": "Rule 2 of Temporary Suspension of Telecom Services Rules 2017",
             "title": "Telecom Suspension Rules",
             "description": "Orders to suspend telecom/internet services must follow due process under these rules."}
        ]
    },
    "violation of right to life": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Personal Liberty",
             "description": "The most fundamental right — no person shall be deprived of life except by procedure established by law."}
        ],
        "ipc_sections": [
            {"section": "Section 302 IPC", "title": "Murder",
             "description": "Whoever commits murder shall be punished with death or imprisonment for life."},
            {"section": "Section 304 IPC", "title": "Culpable Homicide not Amounting to Murder",
             "description": "Punishment for culpable homicide that does not amount to murder."}
        ]
    },
    "extra judicial killing": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life",
             "description": "Even criminals have the right to life; extra-judicial killings are unconstitutional."}
        ],
        "ipc_sections": [
            {"section": "Section 302 IPC", "title": "Murder",
             "description": "Police officers committing fake encounters are liable for murder under Section 302."},
            {"section": "Section 300 IPC", "title": "Murder Definition",
             "description": "Culpable homicide is murder when done with intention to cause death."}
        ]
    },
    "violation of right to privacy": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Privacy",
             "description": "Supreme Court in Justice K.S. Puttaswamy v. Union of India declared privacy a fundamental right under Article 21."}
        ],
        "ipc_sections": [
            {"section": "Section 66E IT Act", "title": "Violation of Privacy",
             "description": "Publishing private images of a person without consent is punishable with imprisonment up to 3 years."},
            {"section": "Section 72 IT Act", "title": "Breach of Confidentiality",
             "description": "Disclosing personal information without consent is punishable under the IT Act."}
        ]
    },
    "illegal search and seizure": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Privacy at Home",
             "description": "Illegal search and seizure violates the right to privacy and personal liberty."}
        ],
        "ipc_sections": [
            {"section": "Section 100 CrPC", "title": "Search of Closed Place",
             "description": "Police must follow procedure under CrPC for conducting searches; illegal searches are prohibited."},
            {"section": "Section 165 CrPC", "title": "Search by Officer in Charge",
             "description": "Police officer conducting a search must record reasons and follow due procedure."}
        ]
    },
    "illegal surveillance": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Privacy",
             "description": "Illegal surveillance without lawful authority violates the fundamental right to privacy."}
        ],
        "ipc_sections": [
            {"section": "Section 5 Indian Telegraph Act", "title": "Phone Tapping",
             "description": "Phone tapping is permissible only on grounds of national security and public emergency, with proper authorization."},
            {"section": "Section 66 IT Act", "title": "Computer Related Offences",
             "description": "Unauthorized access to computer systems and data is punishable."}
        ]
    },
    "religious discrimination": {
        "constitutional_articles": [
            {"article": "Article 15", "title": "Prohibition of Discrimination",
             "description": "The State shall not discriminate against any citizen on grounds of religion, race, caste, sex, or place of birth."},
            {"article": "Article 25", "title": "Freedom of Conscience and Religion",
             "description": "All persons have the right to freely profess, practise and propagate religion."}
        ],
        "ipc_sections": [
            {"section": "Section 153A IPC", "title": "Promoting Enmity Between Groups",
             "description": "Whoever promotes enmity between groups on grounds of religion may be punished up to 3 years."},
            {"section": "Section 295 IPC", "title": "Injuring or Defiling Place of Worship",
             "description": "Whoever destroys or defiles any place of worship shall be punished."}
        ]
    },
    "caste discrimination": {
        "constitutional_articles": [
            {"article": "Article 15", "title": "Non-Discrimination on Caste",
             "description": "State cannot discriminate on grounds of caste."},
            {"article": "Article 17", "title": "Abolition of Untouchability",
             "description": "Untouchability is abolished and its practice in any form is forbidden."}
        ],
        "ipc_sections": [
            {"section": "SC/ST Prevention of Atrocities Act, 1989",
             "title": "Protection of Scheduled Castes and Tribes",
             "description": "Provides stringent punishment for offences against SC/ST communities."}
        ]
    },
    "untouchability": {
        "constitutional_articles": [
            {"article": "Article 17", "title": "Abolition of Untouchability",
             "description": "Untouchability is abolished and its practice in any form is a punishable offence."}
        ],
        "ipc_sections": [
            {"section": "Protection of Civil Rights Act 1955", "title": "Civil Rights Act",
             "description": "Provides punishment for enforcing religious disabilities and social disabilities based on untouchability."}
        ]
    },
    "gender discrimination": {
        "constitutional_articles": [
            {"article": "Article 14", "title": "Equality Before Law",
             "description": "The State shall not deny to any person equality before the law."},
            {"article": "Article 15(1)", "title": "Non-Discrimination on Grounds of Sex",
             "description": "The State shall not discriminate against any citizen on grounds of sex."}
        ],
        "ipc_sections": [
            {"section": "Section 354 IPC", "title": "Assault with Intent to Outrage Modesty",
             "description": "Assault or criminal force used on a woman with intent to outrage her modesty."}
        ]
    },
    "workplace discrimination": {
        "constitutional_articles": [
            {"article": "Article 16", "title": "Equality of Opportunity in Employment",
             "description": "There shall be equality of opportunity for all citizens in matters of public employment."}
        ],
        "ipc_sections": [
            {"section": "Section 4 Equal Remuneration Act", "title": "Equal Pay",
             "description": "Employers must pay equal remuneration to men and women for same work."}
        ]
    },
    "denial of right to education": {
        "constitutional_articles": [
            {"article": "Article 21A", "title": "Right to Education",
             "description": "The State shall provide free and compulsory education to all children of 6-14 years."},
            {"article": "Article 45", "title": "Provision for Early Childhood Care",
             "description": "State shall endeavour to provide early childhood care and education to children."}
        ],
        "ipc_sections": [
            {"section": "RTE Act 2009 Section 3", "title": "Right to Free Education",
             "description": "Every child between 6 and 14 years has the right to free and compulsory education in a neighbourhood school."}
        ]
    },
    "child labour": {
        "constitutional_articles": [
            {"article": "Article 24", "title": "Prohibition of Child Labour",
             "description": "No child below 14 years shall be employed in any factory, mine or hazardous occupation."},
            {"article": "Article 39(e)", "title": "Protection of Children from Exploitation",
             "description": "State policy directs that children are not abused and not forced by economic necessity into unsuitable vocations."}
        ],
        "ipc_sections": [
            {"section": "Child and Adolescent Labour (Prohibition and Regulation) Act 1986 Section 3",
             "title": "Prohibition of Child Labour",
             "description": "Prohibits employment of children below 14 years in any occupation; imprisonment up to 2 years for violators."}
        ]
    },
    "forcible eviction": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Shelter",
             "description": "Supreme Court has held that right to life includes the right to shelter and livelihood."},
            {"article": "Article 300A", "title": "Right to Property",
             "description": "No person shall be deprived of his property save by authority of law."}
        ],
        "ipc_sections": [
            {"section": "Section 441 IPC", "title": "Criminal Trespass",
             "description": "Forceful entry into property to intimidate or annoy is criminal trespass."},
            {"section": "Section 447 IPC", "title": "Punishment for Criminal Trespass",
             "description": "Whoever commits criminal trespass shall be punished with imprisonment or fine."}
        ]
    },
    "illegal land acquisition": {
        "constitutional_articles": [
            {"article": "Article 300A", "title": "Right to Property",
             "description": "Citizens cannot be deprived of property without legal authority."}
        ],
        "ipc_sections": [
            {"section": "Land Acquisition Act 2013", "title": "Right to Fair Compensation",
             "description": "Any land acquisition must follow proper procedure with fair compensation to the owner."},
            {"section": "Section 420 IPC", "title": "Cheating in Property",
             "description": "Cheating involving property transfers is punishable under IPC."}
        ]
    },
    "illegal demolition": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Shelter",
             "description": "Demolition without due process violates Article 21 — the right to shelter forms part of right to life."}
        ],
        "ipc_sections": [
            {"section": "Section 427 IPC", "title": "Mischief Causing Damage",
             "description": "Whoever commits mischief and thereby causes loss or damage shall be punished."}
        ]
    },
    "assault": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Bodily Integrity",
             "description": "Every person has the right to live free from physical harm."}
        ],
        "ipc_sections": [
            {"section": "Section 351 IPC", "title": "Assault",
             "description": "Whoever makes any gesture or preparation intending to cause apprehension of criminal force."},
            {"section": "Section 352 IPC", "title": "Punishment for Assault",
             "description": "Punishment for assault or criminal force otherwise than on grave provocation."},
            {"section": "Section 323 IPC", "title": "Voluntarily Causing Hurt",
             "description": "Imprisonment up to one year for voluntarily causing hurt."}
        ]
    },
    "grievous hurt": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Bodily Integrity",
             "description": "Causing grievous hurt violates the victim's fundamental right to life and dignity."}
        ],
        "ipc_sections": [
            {"section": "Section 320 IPC", "title": "Grievous Hurt Definition",
             "description": "Emasculation, permanent loss of sight, hearing, limb, or disfigurement counts as grievous hurt."},
            {"section": "Section 325 IPC", "title": "Punishment for Grievous Hurt",
             "description": "Whoever voluntarily causes grievous hurt shall be punished with imprisonment up to seven years."}
        ]
    },
    "attempt to murder": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life",
             "description": "Attempt to murder strikes at the most fundamental right — the right to life."}
        ],
        "ipc_sections": [
            {"section": "Section 307 IPC", "title": "Attempt to Murder",
             "description": "Whoever does any act with intention of causing death, if hurt is caused, shall be punished up to life imprisonment."}
        ]
    },
    "criminal intimidation": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life Free from Fear",
             "description": "Threatening a person's life or safety violates their fundamental right."}
        ],
        "ipc_sections": [
            {"section": "Section 503 IPC", "title": "Criminal Intimidation",
             "description": "Threatening with injury to person, reputation or property to cause alarm is criminal intimidation."},
            {"section": "Section 506 IPC", "title": "Punishment for Criminal Intimidation",
             "description": "Punishable with imprisonment up to 2 years, or 7 years if threatened with death or grievous hurt."}
        ]
    },
    "acid attack": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Dignity",
             "description": "Acid attacks cause permanent disfigurement and violate the right to live with dignity."}
        ],
        "ipc_sections": [
            {"section": "Section 326A IPC", "title": "Acid Attack",
             "description": "Voluntarily causing grievous hurt by use of acid — punishable with imprisonment not less than 10 years, may extend to life."},
            {"section": "Section 326B IPC", "title": "Attempt to Throw Acid",
             "description": "Attempting to throw acid — punishable with imprisonment of 5 to 7 years."}
        ]
    },
    "sexual harassment": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life with Dignity",
             "description": "Sexual harassment violates the fundamental right to live with dignity."},
            {"article": "Article 14", "title": "Right to Equality",
             "description": "Women have the right to equal treatment and a safe work environment."}
        ],
        "ipc_sections": [
            {"section": "Section 354A IPC", "title": "Sexual Harassment",
             "description": "Sexual harassment includes unwelcome physical contact, demand for sexual favours, or sexually coloured remarks."},
            {"section": "POSH Act 2013", "title": "Prevention of Sexual Harassment at Workplace",
             "description": "Mandates Internal Committees in workplaces; provides redressal for sexual harassment complaints."}
        ]
    },
    "molestation": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Dignity",
             "description": "Every person has the right to live with dignity, free from sexual offences."}
        ],
        "ipc_sections": [
            {"section": "Section 354 IPC", "title": "Outrage of Modesty",
             "description": "Assault or criminal force against a woman with intent to outrage her modesty — imprisonment up to 5 years."}
        ]
    },
    "rape": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Dignity",
             "description": "Rape is one of the gravest violations of the fundamental right to life and dignity."}
        ],
        "ipc_sections": [
            {"section": "Section 375 IPC", "title": "Rape",
             "description": "Defines rape and its various circumstances under Indian law."},
            {"section": "Section 376 IPC", "title": "Punishment for Rape",
             "description": "Rigorous imprisonment of not less than 10 years, may extend to life imprisonment."},
            {"section": "Section 376D IPC", "title": "Gang Rape",
             "description": "Gang rape punishable with rigorous imprisonment of not less than 20 years, may extend to life."}
        ]
    },
    "sexual assault": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Dignity and Safety",
             "description": "Sexual assault violates the right to live with dignity."}
        ],
        "ipc_sections": [
            {"section": "Section 354B IPC", "title": "Assault with Intent to Disrobe",
             "description": "Assault with intent to disrobe a woman — imprisonment not less than 3 years."},
            {"section": "Section 376 IPC", "title": "Punishment for Sexual Assault",
             "description": "Stringent punishment under IPC for sexual assault."}
        ]
    },
    "eve teasing": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Safety and Dignity",
             "description": "Women have the right to move freely without harassment."}
        ],
        "ipc_sections": [
            {"section": "Section 354 IPC", "title": "Outrage of Modesty",
             "description": "Verbal or physical eve teasing amounts to outraging the modesty of a woman."},
            {"section": "Section 509 IPC", "title": "Word or Gesture to Insult Modesty",
             "description": "Whoever makes any gesture or utters words intended to insult the modesty of a woman."}
        ]
    },
    "outrage of modesty": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Dignity",
             "description": "Every woman has the right to live with dignity."}
        ],
        "ipc_sections": [
            {"section": "Section 354 IPC", "title": "Outrage of Modesty",
             "description": "Assault or criminal force to outrage a woman's modesty — imprisonment up to 5 years."}
        ]
    },
    "theft": {
        "constitutional_articles": [
            {"article": "Article 300A", "title": "Right to Property",
             "description": "No person shall be deprived of his property save by authority of law."}
        ],
        "ipc_sections": [
            {"section": "Section 378 IPC", "title": "Theft",
             "description": "Whoever intending to take dishonestly any movable property out of possession of another person."},
            {"section": "Section 379 IPC", "title": "Punishment for Theft",
             "description": "Imprisonment up to 3 years or fine, or both."}
        ]
    },
    "robbery": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Safety",
             "description": "Robbery threatens the safety and life of the victim."}
        ],
        "ipc_sections": [
            {"section": "Section 390 IPC", "title": "Robbery",
             "description": "In all robbery, there is either theft or extortion."},
            {"section": "Section 392 IPC", "title": "Punishment for Robbery",
             "description": "Whoever commits robbery shall be punished with rigorous imprisonment up to 10 years."}
        ]
    },
    "dacoity": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life",
             "description": "Dacoity (group robbery) threatens lives and constitutes a grave violation of rights."}
        ],
        "ipc_sections": [
            {"section": "Section 391 IPC", "title": "Dacoity",
             "description": "When five or more persons conjointly commit robbery, every person is guilty of dacoity."},
            {"section": "Section 395 IPC", "title": "Punishment for Dacoity",
             "description": "Whoever commits dacoity shall be punished with imprisonment for life or rigorous imprisonment up to 10 years."}
        ]
    },
    "cheating and fraud": {
        "constitutional_articles": [
            {"article": "Article 300A", "title": "Right to Property",
             "description": "Fraud that deprives a person of property violates constitutional protections."}
        ],
        "ipc_sections": [
            {"section": "Section 415 IPC", "title": "Cheating",
             "description": "Whoever deceives any person, fraudulently or dishonestly inducing that person to deliver any property."},
            {"section": "Section 420 IPC", "title": "Cheating and Dishonestly Inducing Delivery of Property",
             "description": "Cheating that causes loss — imprisonment up to 7 years plus fine."}
        ]
    },
    "forgery": {
        "constitutional_articles": [
            {"article": "Article 300A", "title": "Right to Property via Documents",
             "description": "Forgery used to deprive someone of property or rights is unconstitutional."}
        ],
        "ipc_sections": [
            {"section": "Section 463 IPC", "title": "Forgery",
             "description": "Making false documents with intent to cause harm or support a claim is forgery."},
            {"section": "Section 465 IPC", "title": "Punishment for Forgery",
             "description": "Imprisonment up to 2 years, or fine, or both."},
            {"section": "Section 471 IPC", "title": "Using Forged Document as Genuine",
             "description": "Using a document known to be forged as if it were genuine — same punishment as forgery."}
        ]
    },
    "bribery": {
        "constitutional_articles": [
            {"article": "Article 14", "title": "Right to Equal Treatment",
             "description": "Bribery distorts equal treatment under law."}
        ],
        "ipc_sections": [
            {"section": "Section 171B IPC", "title": "Bribery",
             "description": "Giving gratification to induce a person to exercise electoral right."},
            {"section": "Prevention of Corruption Act 1988 Section 8", "title": "Taking Gratification",
             "description": "Public servant taking gratification to influence another public servant is punishable."}
        ]
    },
    "corruption": {
        "constitutional_articles": [
            {"article": "Article 14", "title": "Right to Equality",
             "description": "Corruption undermines equal access to government services and justice."}
        ],
        "ipc_sections": [
            {"section": "Prevention of Corruption Act 1988 Section 7", "title": "Public Servant Taking Bribe",
             "description": "Public servant taking illegal gratification for official act — imprisonment up to 7 years."},
            {"section": "Section 161 IPC", "title": "Public Servant Taking Gratification",
             "description": "Taking illegal gratification as a motive or reward for official acts."}
        ]
    },
    "domestic violence": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Life and Dignity at Home",
             "description": "Every person, including married women, has the right to live free from violence."},
            {"article": "Article 14", "title": "Right to Equality",
             "description": "Women have equal rights and cannot be subjected to violence."}
        ],
        "ipc_sections": [
            {"section": "Section 498A IPC", "title": "Cruelty by Husband or Relatives",
             "description": "Husband or relatives subjecting a woman to cruelty — imprisonment up to 3 years plus fine."},
            {"section": "Protection of Women from Domestic Violence Act 2005",
             "title": "Domestic Violence Act",
             "description": "Provides civil remedies, protection orders, residence orders, and monetary relief to victims."}
        ]
    },
    "dowry harassment": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Dignified Life",
             "description": "Dowry harassment violates the right to live a dignified life."}
        ],
        "ipc_sections": [
            {"section": "Section 498A IPC", "title": "Cruelty Related to Dowry",
             "description": "Husband or his relatives subjecting a woman to cruelty related to dowry."},
            {"section": "Dowry Prohibition Act 1961", "title": "Prohibition of Dowry",
             "description": "Giving or taking dowry is a criminal offence punishable with imprisonment up to 5 years."}
        ]
    },
    "dowry demand": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Dignified Life",
             "description": "Dowry demand violates dignity and life of women."}
        ],
        "ipc_sections": [
            {"section": "Section 304B IPC", "title": "Dowry Death",
             "description": "If a woman dies within 7 years of marriage under suspicious circumstances connected to dowry demand."},
            {"section": "Dowry Prohibition Act 1961 Section 3", "title": "Dowry Demand Prohibition",
             "description": "Demanding dowry is punishable with imprisonment not less than 5 years and a fine."}
        ]
    },
    "defamation": {
        "constitutional_articles": [
            {"article": "Article 19(2)", "title": "Reasonable Restriction on Speech",
             "description": "Freedom of speech does not extend to making false defamatory statements."}
        ],
        "ipc_sections": [
            {"section": "Section 499 IPC", "title": "Defamation",
             "description": "Whoever makes or publishes any imputation concerning any person intending to harm their reputation."},
            {"section": "Section 500 IPC", "title": "Punishment for Defamation",
             "description": "Imprisonment up to 2 years, or fine, or both."}
        ]
    },
    "environmental pollution": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Healthy Environment",
             "description": "Supreme Court held that right to life includes the right to a clean and healthy environment."},
            {"article": "Article 48A", "title": "Protection of Environment",
             "description": "State shall endeavour to protect and improve the environment and safeguard forests and wildlife."}
        ],
        "ipc_sections": [
            {"section": "Environment Protection Act 1986 Section 15", "title": "Penalty for Pollution",
             "description": "Whoever fails to comply with environmental regulations — imprisonment up to 5 years plus fine."},
            {"section": "Section 268 IPC", "title": "Public Nuisance",
             "description": "Acts that cause injury or danger or annoyance to public health constitute public nuisance."}
        ]
    },
    "noise pollution": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Peaceful Life",
             "description": "Right to live in peace, free from excessive noise pollution."}
        ],
        "ipc_sections": [
            {"section": "Noise Pollution Rules 2000", "title": "Noise Standards",
             "description": "Prescribe ambient noise standards for different zones; violations attract penalties."},
            {"section": "Section 268 IPC", "title": "Public Nuisance",
             "description": "Causing common injury or nuisance to the public through noise."}
        ]
    },
    "hazardous waste disposal": {
        "constitutional_articles": [
            {"article": "Article 21", "title": "Right to Safe Environment",
             "description": "Dumping hazardous waste endangers health and violates the right to life."}
        ],
        "ipc_sections": [
            {"section": "Hazardous Waste Rules 2016", "title": "Hazardous Waste Management",
             "description": "Proper disposal of hazardous waste is mandatory; violations attract criminal liability."},
            {"section": "Section 277 IPC", "title": "Fouling Water of Public Spring",
             "description": "Whoever voluntarily corrupts or fouls the water of any public spring or reservoir."}
        ]
    },
    "prolonged detention": {
        "constitutional_articles": [
            {"article": "Article 22(2)", "title": "Produced before Magistrate within 24 hrs",
             "description": "No arrested person shall be detained beyond 24 hours without magistrate's authority."},
            {"article": "Article 21", "title": "Right to Personal Liberty",
             "description": "Prolonged detention without trial violates personal liberty."}
        ],
        "ipc_sections": [
            {"section": "Section 57 CrPC", "title": "Detention Limit",
             "description": "No person shall be detained in custody for more than 24 hours without production before a magistrate."}
        ]
    },
}

# ─────────────────────────────────────────────
# REQUEST MODEL
# ─────────────────────────────────────────────
class AnalysisRequest(BaseModel):
    text: str

# ─────────────────────────────────────────────
# CORE FUNCTIONS
# ─────────────────────────────────────────────
def preprocess(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^\w\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def layman_to_legal(text: str) -> Dict[str, str]:
    """Map layman phrases to legal terms."""
    converted = {}
    for phrase, legal_term in LEGAL_THESAURUS.items():
        # check exact phrase or significant keyword overlap
        phrase_words = set(phrase.lower().split())
        text_words = set(text.lower().split())
        # require majority of phrase words to appear
        overlap = phrase_words & text_words
        if len(overlap) >= max(1, len(phrase_words) - 1):
            converted[phrase] = legal_term
    return converted

def detect_legal_concepts(text: str, converted: Dict[str, str]) -> List[str]:
    """Return unique list of detected legal concepts."""
    concepts = list(set(converted.values()))
    # Also check legal terms directly in the text
    for phrase, legal_term in LEGAL_THESAURUS.items():
        if legal_term.lower() in text.lower() and legal_term not in concepts:
            concepts.append(legal_term)
    return concepts

def map_to_laws(concepts: List[str]) -> Dict[str, Any]:
    constitutional = []
    ipc = []
    seen_articles = set()
    seen_sections = set()

    for concept in concepts:
        mapping = LAW_MAPPING.get(concept)
        if mapping:
            for art in mapping.get("constitutional_articles", []):
                if art["article"] not in seen_articles:
                    seen_articles.add(art["article"])
                    constitutional.append({**art, "concept": concept})
            for sec in mapping.get("ipc_sections", []):
                if sec["section"] not in seen_sections:
                    seen_sections.add(sec["section"])
                    ipc.append({**sec, "concept": concept})

    return {"constitutional_articles": constitutional, "ipc_sections": ipc}

def compute_confidence(concepts: List[str], laws: Dict) -> float:
    if not concepts:
        return 0.0
    total_laws = len(laws["constitutional_articles"]) + len(laws["ipc_sections"])
    score = min(100.0, (len(concepts) * 20) + (total_laws * 5))
    return round(score, 1)

# ─────────────────────────────────────────────
# API ENDPOINTS
# ─────────────────────────────────────────────
@app.get("/")
def root():
    return {"message": "Legal Analysis API is running", "version": "1.0.0"}

@app.post("/analyze")
def analyze(request: AnalysisRequest):
    original = request.text.strip()
    if not original:
        return {"error": "Empty input"}

    processed = preprocess(original)
    converted = layman_to_legal(processed)
    concepts = detect_legal_concepts(processed, converted)
    laws = map_to_laws(concepts)
    confidence = compute_confidence(concepts, laws)

    return {
        "original_text": original,
        "processed_text": processed,
        "layman_to_legal_mapping": converted,
        "detected_concepts": concepts,
        "constitutional_articles": laws["constitutional_articles"],
        "ipc_sections": laws["ipc_sections"],
        "confidence_score": confidence,
        "total_concepts": len(concepts),
        "total_articles": len(laws["constitutional_articles"]),
        "total_sections": len(laws["ipc_sections"]),
    }

@app.get("/thesaurus")
def get_thesaurus():
    return {"entries": len(LEGAL_THESAURUS), "data": LEGAL_THESAURUS}

@app.get("/health")
def health():
    return {"status": "healthy"}