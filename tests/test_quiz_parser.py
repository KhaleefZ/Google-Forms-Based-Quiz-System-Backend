import pytest
from app.services.quiz_parser import quiz_parser


class TestQuizParser:
    
    def test_parse_standard_format(self):
        """Test parsing standard Q1: format"""
        quiz_text = """Q1: What is the capital of France?
A) London
B) Berlin
C) Paris *
D) Madrid

Q2: Which planet is closest to the Sun?
A) Venus
B) Mercury *
C) Earth
D) Mars"""
        
        result = quiz_parser.parse_with_validation(quiz_text)
        
        assert result["is_valid"]
        assert result["total_questions"] == 2
        assert len(result["validation_errors"]) == 0
        
        # Check first question
        q1 = result["questions"][0]
        assert q1.question == "What is the capital of France?"
        assert len(q1.options) == 4
        assert q1.options[2].is_correct  # Paris
        assert not q1.options[0].is_correct  # London
        
        # Check second question
        q2 = result["questions"][1]
        assert q2.question == "Which planet is closest to the Sun?"
        assert q2.options[1].is_correct  # Mercury
    
    def test_parse_simple_format(self):
        """Test parsing simple numbered format"""
        quiz_text = """1. What is 2 + 2?
a) 3
b) 4 (correct)
c) 5
d) 6

2. What color is the sky?
a) Red
b) Blue (correct)
c) Green
d) Yellow"""
        
        result = quiz_parser.parse_with_validation(quiz_text)
        
        assert result["is_valid"]
        assert result["total_questions"] == 2
        
        q1 = result["questions"][0]
        assert "2 + 2" in q1.question
        assert q1.options[1].is_correct  # 4
        
        q2 = result["questions"][1]
        assert "color" in q2.question
        assert q2.options[1].is_correct  # Blue
    
    def test_parse_markdown_format(self):
        """Test parsing markdown format"""
        quiz_text = """## Question 1
What is the largest ocean?
- Atlantic
- **Pacific**
- Indian
- Arctic

## Question 2
Who wrote Romeo and Juliet?
- Charles Dickens
- **William Shakespeare**
- Mark Twain
- Jane Austen"""
        
        result = quiz_parser.parse_with_validation(quiz_text)
        
        assert result["is_valid"]
        assert result["total_questions"] == 2
        
        q1 = result["questions"][0]
        assert "largest ocean" in q1.question
        assert q1.options[1].is_correct  # Pacific
        
        q2 = result["questions"][1]
        assert "Romeo and Juliet" in q2.question
        assert q2.options[1].is_correct  # Shakespeare
    
    def test_validation_no_correct_answer(self):
        """Test validation when no correct answer is marked"""
        quiz_text = """Q1: What is the capital of France?
A) London
B) Berlin
C) Paris
D) Madrid"""
        
        result = quiz_parser.parse_with_validation(quiz_text)
        
        assert not result["is_valid"]
        assert "No correct answer marked" in result["validation_errors"][0]
    
    def test_validation_multiple_correct_answers(self):
        """Test validation when multiple correct answers are marked"""
        quiz_text = """Q1: What is the capital of France?
A) London *
B) Berlin
C) Paris *
D) Madrid"""
        
        result = quiz_parser.parse_with_validation(quiz_text)
        
        assert not result["is_valid"]
        assert "Multiple correct answers marked" in result["validation_errors"][0]
    
    def test_validation_too_few_options(self):
        """Test validation when too few options are provided"""
        quiz_text = """Q1: What is the capital of France?
A) Paris *"""
        
        result = quiz_parser.parse_with_validation(quiz_text)
        
        assert not result["is_valid"]
        assert "Must have at least 2 options" in result["validation_errors"][0]
    
    def test_empty_quiz_text(self):
        """Test parsing empty quiz text"""
        result = quiz_parser.parse_with_validation("")
        
        assert result["total_questions"] == 0
        assert result["is_valid"]  # Empty is technically valid
    
    def test_mixed_formats(self):
        """Test that mixed formats don't work well together"""
        quiz_text = """Q1: Standard format question?
A) Option 1 *
B) Option 2

1. Simple format question?
a) Option 1
b) Option 2 (correct)"""
        
        result = quiz_parser.parse_with_validation(quiz_text)
        
        # Should still parse but might not capture all questions correctly
        assert result["total_questions"] >= 1