import re
from typing import List, Dict, Any, Optional
from app.models.quiz import MCQuestion, MCQOption


class QuizParser:
    """
    Parser for converting structured quiz text into MCQ format.
    
    Supported formats:
    1. Standard format:
       Q1: Question text?
       A) Option 1
       B) Option 2  
       C) Option 3 *
       D) Option 4
       
    2. Simple format:
       1. Question text?
       a) Option 1
       b) Option 2
       c) Option 3 (correct)
       d) Option 4
       
    3. Markdown format:
       ## Question 1
       What is the capital of France?
       - Option 1
       - Option 2
       - **Option 3** (correct answer marked with bold)
       - Option 4
    """
    
    def __init__(self):
        self.question_patterns = [
            # Q1: format
            r'^Q\d+[:.]?\s*(.+?)$',
            # 1. format  
            r'^\d+[:.]?\s*(.+?)$',
            # ## format
            r'^#{1,3}\s*(.+?)$'
        ]
        
        self.option_patterns = [
            # A) B) C) D) format
            r'^([A-Da-d])\)\s*(.+?)(\s*\*)?$',
            # a) b) c) d) format
            r'^([A-Da-d])\)\s*(.+?)(\s*\(correct\))?$',
            # - format (markdown)
            r'^[-*]\s*\*\*(.+?)\*\*.*?$',  # Bold option (correct)
            r'^[-*]\s*(.+?)$'  # Regular option
        ]
    
    def parse_quiz_text(self, quiz_text: str) -> List[MCQuestion]:
        """Parse structured quiz text into MCQuestion objects"""
        questions = []
        lines = [line.strip() for line in quiz_text.split('\n') if line.strip()]
        
        current_question = None
        current_options = []
        
        i = 0
        while i < len(lines):
            line = lines[i]
            
            # Check if this is a question
            question_text = self._extract_question(line)
            if question_text:
                # Save previous question if exists
                if current_question and current_options:
                    questions.append(MCQuestion(
                        question=current_question,
                        options=current_options
                    ))
                
                # Start new question
                current_question = question_text
                current_options = []
                i += 1
                continue
            
            # Check if this is an option
            option = self._extract_option(line)
            if option and current_question:
                current_options.append(option)
                i += 1
                continue
            
            i += 1
        
        # Don't forget the last question
        if current_question and current_options:
            questions.append(MCQuestion(
                question=current_question,
                options=current_options
            ))
        
        return questions
    
    def _extract_question(self, line: str) -> Optional[str]:
        """Extract question text from a line"""
        for pattern in self.question_patterns:
            match = re.match(pattern, line, re.IGNORECASE)
            if match:
                return match.group(1).strip()
        return None
    
    def _extract_option(self, line: str) -> Optional[MCQOption]:
        """Extract option from a line"""
        # Check for A) B) C) D) format with * for correct answer
        match = re.match(r'^([A-Da-d])\)\s*(.+?)(\s*\*)?$', line, re.IGNORECASE)
        if match:
            option_text = match.group(2).strip()
            is_correct = match.group(3) is not None
            return MCQOption(text=option_text, is_correct=is_correct)
        
        # Check for a) b) c) d) format with (correct) marker
        match = re.match(r'^([A-Da-d])\)\s*(.+?)(\s*\(correct\))?$', line, re.IGNORECASE)
        if match:
            option_text = match.group(2).strip()
            is_correct = match.group(3) is not None
            return MCQOption(text=option_text, is_correct=is_correct)
        
        # Check for markdown bold format (correct answer)
        match = re.match(r'^[-*]\s*\*\*(.+?)\*\*.*?$', line)
        if match:
            option_text = match.group(1).strip()
            return MCQOption(text=option_text, is_correct=True)
        
        # Check for regular markdown option
        match = re.match(r'^[-*]\s*(.+?)$', line)
        if match:
            option_text = match.group(1).strip()
            # Check if it contains (correct) marker
            if '(correct)' in option_text.lower():
                option_text = re.sub(r'\s*\(correct\)', '', option_text, flags=re.IGNORECASE).strip()
                return MCQOption(text=option_text, is_correct=True)
            return MCQOption(text=option_text, is_correct=False)
        
        return None
    
    def parse_with_validation(self, quiz_text: str) -> Dict[str, Any]:
        """Parse quiz text and return results with validation info"""
        questions = self.parse_quiz_text(quiz_text)
        
        validation_errors = []
        warnings = []
        
        for i, question in enumerate(questions, 1):
            # Check if question has at least 2 options
            if len(question.options) < 2:
                validation_errors.append(f"Question {i}: Must have at least 2 options")
            
            # Check if question has exactly one correct answer
            correct_count = sum(1 for opt in question.options if opt.is_correct)
            if correct_count == 0:
                validation_errors.append(f"Question {i}: No correct answer marked")
            elif correct_count > 1:
                validation_errors.append(f"Question {i}: Multiple correct answers marked")
            
            # Check for very short options
            for j, option in enumerate(question.options):
                if len(option.text.strip()) < 2:
                    warnings.append(f"Question {i}, Option {j+1}: Very short option text")
        
        return {
            "questions": questions,
            "total_questions": len(questions),
            "validation_errors": validation_errors,
            "warnings": warnings,
            "is_valid": len(validation_errors) == 0
        }
    
    def get_sample_formats(self) -> Dict[str, str]:
        """Return sample quiz formats for documentation"""
        return {
            "standard_format": """Q1: What is the capital of France?
A) London
B) Berlin  
C) Paris *
D) Madrid

Q2: Which planet is closest to the Sun?
A) Venus
B) Mercury *
C) Earth
D) Mars""",
            
            "simple_format": """1. What is 2 + 2?
a) 3
b) 4 (correct)
c) 5
d) 6

2. What color is the sky?
a) Red
b) Blue (correct)
c) Green
d) Yellow""",
            
            "markdown_format": """## Question 1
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
        }


# Global instance
quiz_parser = QuizParser()