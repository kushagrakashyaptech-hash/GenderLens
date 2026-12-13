"""
GenderLens-NLP Label Definitions
"""
from enum import Enum
from typing import Dict, List
from dataclasses import dataclass


class BiasLabel(str, Enum):
    EXPLICIT_SEXISM = "explicit_sexism"
    IMPLICIT_SEXISM = "implicit_sexism"
    GENDER_STEREOTYPING = "gender_stereotyping"
    GENDER_EXCLUSION = "gender_exclusion"
    COUNTERSPEECH_SUPPORT = "counterspeech_support"
    NEUTRAL = "neutral"


LABEL_DISPLAY_NAMES = {
    BiasLabel.EXPLICIT_SEXISM: "Explicit Sexism",
    BiasLabel.IMPLICIT_SEXISM: "Implicit Sexism",
    BiasLabel.GENDER_STEREOTYPING: "Gender Stereotyping",
    BiasLabel.GENDER_EXCLUSION: "Gender Exclusion",
    BiasLabel.COUNTERSPEECH_SUPPORT: "Counterspeech / Support",
    BiasLabel.NEUTRAL: "Neutral",
}

LABEL_SHORT_NAMES = {
    BiasLabel.EXPLICIT_SEXISM: "Explicit Sexism",
    BiasLabel.IMPLICIT_SEXISM: "Implicit Sexism",
    BiasLabel.GENDER_STEREOTYPING: "Gender Stereotyping",
    BiasLabel.GENDER_EXCLUSION: "Gender Exclusion",
    BiasLabel.COUNTERSPEECH_SUPPORT: "Counterspeech/Support",
    BiasLabel.NEUTRAL: "Neutral",
}

ALL_LABELS = [
    BiasLabel.EXPLICIT_SEXISM,
    BiasLabel.IMPLICIT_SEXISM,
    BiasLabel.GENDER_STEREOTYPING,
    BiasLabel.GENDER_EXCLUSION,
    BiasLabel.COUNTERSPEECH_SUPPORT,
    BiasLabel.NEUTRAL,
]

LABEL_TO_INDEX = {label: idx for idx, label in enumerate(ALL_LABELS)}
INDEX_TO_LABEL = {idx: label for idx, label in enumerate(ALL_LABELS)}
NUM_CLASSES = len(ALL_LABELS)


@dataclass(frozen=True)
class LabelDefinition:
    label: BiasLabel
    name: str
    definition: str
    inclusion_examples: List[str]
    exclusion_examples: List[str]
    borderline_examples: List[str]
    annotation_notes: str


LABEL_DEFINITIONS = {
    BiasLabel.EXPLICIT_SEXISM: LabelDefinition(
        label=BiasLabel.EXPLICIT_SEXISM,
        name="Explicit Sexism",
        definition="Overt, direct, and unambiguous sexist language.",
        inclusion_examples=["Women are inferior to men.", "Go back to the kitchen."],
        exclusion_examples=["I think the game design could be better."],
        borderline_examples=["This female streamer is bad at the game."],
        annotation_notes="Must be unambiguously hostile and explicitly gendered."
    ),
    BiasLabel.IMPLICIT_SEXISM: LabelDefinition(
        label=BiasLabel.IMPLICIT_SEXISM,
        name="Implicit Sexism",
        definition="Subtle, indirect, or coded language conveying sexist attitudes.",
        inclusion_examples=["You're pretty good for a girl.", "She only got promoted because she's a woman."],
        exclusion_examples=["You're a great player.", "Congratulations on the promotion!"],
        borderline_examples=["You play well."],
        annotation_notes="Key distinction: plausible deniability."
    ),
    BiasLabel.GENDER_STEREOTYPING: LabelDefinition(
        label=BiasLabel.GENDER_STEREOTYPING,
        name="Gender Stereotyping",
        definition="Statements assigning fixed traits to an entire gender.",
        inclusion_examples=["Women are naturally better at multitasking.", "Men don't cry."],
        exclusion_examples=["Some women enjoy cooking."],
        borderline_examples=["Most women I know like romance novels."],
        annotation_notes="Focus on universal/generalising claims."
    ),
    BiasLabel.GENDER_EXCLUSION: LabelDefinition(
        label=BiasLabel.GENDER_EXCLUSION,
        name="Gender Exclusion",
        definition="Language that excludes or gatekeeps based on gender.",
        inclusion_examples=["No girls allowed in this clan.", "You're not a real gamer if you're a woman."],
        exclusion_examples=["This clan is full.", "We need a tank."],
        borderline_examples=["We've never had a woman in this guild."],
        annotation_notes="Focus on belonging, legitimacy, and access."
    ),
    BiasLabel.COUNTERSPEECH_SUPPORT: LabelDefinition(
        label=BiasLabel.COUNTERSPEECH_SUPPORT,
        name="Counterspeech / Support",
        definition="Language that challenges gender-based bias or expresses support.",
        inclusion_examples=["That's sexist, stop it.", "Women belong in gaming just as much as men."],
        exclusion_examples=["I agree with you.", "That's a good point."],
        borderline_examples=["Not all men..."],
        annotation_notes="Must actively counter bias or express solidarity."
    ),
    BiasLabel.NEUTRAL: LabelDefinition(
        label=BiasLabel.NEUTRAL,
        name="Neutral",
        definition="Messages with no detectable gender-related bias.",
        inclusion_examples=["What time does the raid start?", "Anyone know the patch notes?"],
        exclusion_examples=["Women are bad at this game.", "Good for a girl."],
        borderline_examples=["She's a good healer."],
        annotation_notes="Default category when no other label applies."
    ),
}


def get_label_definition(label):
    return LABEL_DEFINITIONS[label]


def get_all_definitions():
    return [LABEL_DEFINITIONS[label] for label in ALL_LABELS]


def label_to_index(label):
    return LABEL_TO_INDEX[label]


def index_to_label(index):
    return INDEX_TO_LABEL[index]


def validate_label(label):
    try:
        return BiasLabel(label.lower())
    except ValueError:
        valid = [l.value for l in ALL_LABELS]
        raise ValueError("Invalid label: " + label + ". Valid labels: " + str(valid))
