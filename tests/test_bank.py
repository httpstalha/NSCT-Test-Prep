import pytest
from nsct_prep.questions import QuestionBank, curated_questions, generated_questions
from nsct_prep.models import DOMAINS

@pytest.fixture(scope="module")
def bank(): return QuestionBank()

def test_bank_is_big(bank): assert len(bank) >= 300
def test_all_domains_present(bank):
    for d in DOMAINS: assert len(bank.by_domain(d)) >= 10, d
def test_curated_count(): assert len(curated_questions()) >= 90
def test_generated_count(): assert len(generated_questions()) >= 200
def test_unique_ids(bank):
    ids=[q.id for q in bank.questions]; assert len(ids)==len(set(ids))
@pytest.mark.parametrize("idx", range(0,300,10))
def test_question_shape(bank, idx):
    q=bank.questions[idx]
    assert len(q.options)==4 and len(set(q.options))==4
    assert 0<=q.answer_index<4 and q.explanation and q.prompt
    assert -3<=q.difficulty<=3 and q.discrimination>0
@pytest.mark.parametrize("domain", DOMAINS)
def test_domain_questions_valid(bank, domain):
    for q in bank.by_domain(domain)[:5]:
        assert q.domain==domain and q.check(q.answer_index)
        assert not q.check((q.answer_index+1)%4)
def test_public_hides_answer(bank):
    pub=bank.questions[0].public()
    assert "answer_index" not in pub and "explanation" not in pub
def test_stats(bank):
    s=bank.stats(); assert s["total"]==len(bank)
    assert sum(s["by_domain"].values())==len(bank)
