import pytest

from trialcheck.core import check, disproved, numbers, outcome_at, sentences
from trialcheck.pubmed import fetch, parse

# A made-up trial, in the style of a real abstract.
ABSTRACT = ("We randomly assigned 400 patients to receive drug A or placebo. Median progression-free survival was 9.1 months in the drug A group and "
            "4.2 months in the placebo group (hazard ratio for disease progression or death, 0.45; 95% CI, 0.33 to 0.61; P<0.001). Median overall survival "
            "was 20.3 months and 18.8 months, respectively (hazard ratio for death, 0.90; P=0.31). The response rate was higher with drug A (41.5% vs. 20.7%), "
            "and grade 3 or 4 adverse events occurred in 52% of the drug A group.")


def never(*_):
    raise AssertionError("the model should not have been asked")


def test_sentences_do_not_break_at_vs():
    assert len(sentences(ABSTRACT)) == 4


@pytest.mark.parametrize("claim, found", [
    ("At 12 months, 79.2% were alive.", ["79.2"]),
    ("The 18-month rate was 44.2%.", ["44.2"]),
    ("Grade 3, 4 or 5 events occurred in 53.3% of patients.", ["53.3"]),
    ("177Lu-PSMA-617 gave a median of 8.7 months.", ["8.7"]),
])
def test_only_results_count_as_numbers(claim, found):
    assert numbers(claim) == found


def test_progression_or_death_is_not_read_as_death():
    text = "hazard ratio for disease progression or death, 0.45"
    assert outcome_at(text, text.find("0.45")) == "progression-free survival"


@pytest.mark.parametrize("claim, reason", [
    ("Median overall survival was 21.3 months with drug A.", "21.3 is not in the abstract"),
    ("Median overall survival was 9.1 months with drug A.", "9.1 is the progression-free survival result, not survival"),
    ("The hazard ratio for death was 0.45 with drug A.", "0.45 is the progression-free survival result, not survival"),
])
def test_code_proves_these_wrong_without_a_model(claim, reason):
    assert check(claim, ABSTRACT, ask=never) == (False, reason)


def test_code_does_not_object_to_true_claims():
    for claim in ("Median progression-free survival was 9.1 months with drug A.", "The response rate was 41.5% against 20.7%.",
                  "The hazard ratio for death was 0.90."):
        assert disproved(claim, ABSTRACT) is None


def test_a_rejection_that_does_not_hold_up_is_dropped():
    answers = iter([{"reason": "?", "supported": "no"}, {"abstract_says": "41.5%", "mistake": "NOTHING", "wrong": "no"}])
    assert check("The response rate was 41.5% with drug A.", ABSTRACT, ask=lambda *_: next(answers))[0] is True


def test_a_rejection_that_holds_up_stands():
    answers = iter([{"reason": "?", "supported": "no"}, {"abstract_says": "P=0.31", "mistake": "survival did not differ", "wrong": "yes"}])
    assert check("Drug A significantly improved overall survival.", ABSTRACT, ask=lambda *_: next(answers)) == (False, "survival did not differ")


def test_retracted_papers_are_noticed():
    xml = "<S><PubmedArticle><ArticleTitle>T</ArticleTitle><Abstract><AbstractText>A b.</AbstractText></Abstract><PublicationType>{}</PublicationType></PubmedArticle></S>"
    assert parse(xml.format("Retracted Publication"))["retracted"] is True
    assert parse(xml.format("Journal Article")) == {"title": "T", "abstract": "A b.", "retracted": False}


def test_ids_are_checked():
    with pytest.raises(ValueError):
        fetch("../secret")
