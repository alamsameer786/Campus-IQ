import random
from typing import List, Dict, Any
from .models import QuestionBank, QuizTemplate, GeneratedQuiz

class QuizGenerator:
    """Generate quizzes dynamically from question bank"""
    
    def __init__(self, template_id=None):
        self.template = None
        if template_id:
            self.template = QuizTemplate.objects.get(id=template_id)
    
    def generate_quiz(self, user, custom_params=None) -> GeneratedQuiz:
        """Generate a new quiz"""
        if custom_params:
            params = custom_params
        elif self.template:
            params = {
                'semester': self.template.semester,
                'subject': self.template.subject,
                'topic': self.template.topic,
                'difficulty': self.template.difficulty,
                'total_questions': self.template.total_questions,
                'mcq_count': self.template.mcq_count,
                'tf_count': self.template.tf_count,
                'short_count': self.template.short_count,
            }
        else:
            raise ValueError("Either template or custom parameters required")
        
        # Get questions based on parameters
        questions = self._select_questions(params)
        
        # Create quiz instance
        quiz = GeneratedQuiz.objects.create(
            title=f"{params['subject']} - {params['difficulty'].title()} Quiz",
            description=f"Quiz on {params['subject']} ({params.get('topic', 'General')})",
            template=self.template,
            semester=params['semester'],
            subject=params['subject'],
            topic=params.get('topic', ''),
            difficulty=params['difficulty'],
            questions=[str(q.id) for q in questions],
            generated_by=user,
            time_limit=30,
            total_questions=len(questions),
        )
        
        return quiz
    
    def _select_questions(self, params: Dict) -> List[QuestionBank]:
        """Select questions based on criteria"""
        filters = {
            'semester': params['semester'],
            'subject': params['subject'],
            'difficulty': params['difficulty'],
            'is_approved': True,
        }
        
        if params.get('topic'):
            filters['topic__icontains'] = params['topic']
        
        # Get all questions matching filters
        all_questions = QuestionBank.objects.filter(**filters)
        
        # Separate by type
        mcq_questions = list(all_questions.filter(question_type='mcq'))
        tf_questions = list(all_questions.filter(question_type='tf'))
        short_questions = list(all_questions.filter(question_type='short'))
        
        # Select required number of each type
        selected_questions = []
        
        # Select MCQ questions
        mcq_count = min(params.get('mcq_count', 5), len(mcq_questions))
        if mcq_questions:
            selected_questions.extend(random.sample(mcq_questions, mcq_count))
        
        # Select True/False questions
        tf_count = min(params.get('tf_count', 3), len(tf_questions))
        if tf_questions:
            selected_questions.extend(random.sample(tf_questions, tf_count))
        
        # Select Short Answer questions
        short_count = min(params.get('short_count', 2), len(short_questions))
        if short_questions:
            selected_questions.extend(random.sample(short_questions, short_count))
        
        # If not enough questions, fill with any type
        total_needed = params.get('total_questions', 10)
        if len(selected_questions) < total_needed:
            remaining = total_needed - len(selected_questions)
            all_available = list(all_questions.exclude(id__in=[q.id for q in selected_questions]))
            if all_available:
                selected_questions.extend(random.sample(all_available, 
                                                      min(remaining, len(all_available))))
        
        # Shuffle questions
        random.shuffle(selected_questions)
        
        return selected_questions
    
    def get_question_details(self, question_ids: List[str]) -> List[Dict]:
        """Get detailed information for questions"""
        questions = QuestionBank.objects.filter(id__in=question_ids)
        result = []
        
        for q in questions:
            question_data = {
                'id': str(q.id),
                'text': q.question_text,
                'type': q.question_type,
                'difficulty': q.difficulty,
                'explanation': q.explanation,
            }
            
            if q.question_type == 'mcq':
                question_data.update({
                    'options': {
                        'A': q.option_a,
                        'B': q.option_b,
                        'C': q.option_c,
                        'D': q.option_d,
                    },
                    'correct_answer': q.correct_answer,
                })
            elif q.question_type == 'tf':
                question_data.update({
                    'correct_answer': 'True' if q.is_true else 'False',
                })
            elif q.question_type == 'short':
                question_data.update({
                    'expected_answer': q.expected_answer,
                    'keywords': q.keywords,
                })
            
            result.append(question_data)
        
        return result
    
    def validate_answer(self, question_id: str, user_answer: str) -> Dict:
        """Validate user's answer and provide feedback"""
        try:
            question = QuestionBank.objects.get(id=question_id)
            
            if question.question_type == 'mcq':
                is_correct = (user_answer.upper() == question.correct_answer)
                feedback = f"Correct answer is {question.correct_answer}"
                
            elif question.question_type == 'tf':
                correct_answer = 'True' if question.is_true else 'False'
                is_correct = (user_answer.lower() == correct_answer.lower())
                feedback = f"The statement is {correct_answer}"
                
            elif question.question_type == 'short':
                # For short answers, check keywords
                user_answer_lower = user_answer.lower()
                keywords_present = []
                for keyword in question.keywords:
                    if keyword.lower() in user_answer_lower:
                        keywords_present.append(keyword)
                
                is_correct = len(keywords_present) >= max(1, len(question.keywords) // 2)
                feedback = f"Expected keywords: {', '.join(question.keywords)}"
                
                if keywords_present:
                    feedback += f"\nYou mentioned: {', '.join(keywords_present)}"
            
            return {
                'is_correct': is_correct,
                'feedback': feedback,
                'explanation': question.explanation,
            }
            
        except QuestionBank.DoesNotExist:
            return {
                'is_correct': False,
                'feedback': 'Question not found',
                'explanation': '',
            }
    
    def generate_quiz_from_notes(self, note_content: str, num_questions: int = 10) -> List[Dict]:
        """Generate quiz questions from note content (AI-powered)"""
        import nltk
        from nltk.tokenize import sent_tokenize
        import re
        
        # Extract key sentences
        sentences = sent_tokenize(note_content)
        
        questions = []
        for sentence in sentences[:num_questions * 2]:  # Process more sentences than needed
            if len(sentence.split()) > 8:  # Skip very short sentences
                question = self._generate_question_from_sentence(sentence)
                if question:
                    questions.append(question)
            
            if len(questions) >= num_questions:
                break
        
        return questions
    
    def _generate_question_from_sentence(self, sentence: str) -> Dict:
        """Generate a question from a sentence"""
        import random
        
        # Clean sentence
        sentence = sentence.strip('.')
        
        # Question types with weights
        question_types = [
            ('mcq', 0.6),
            ('tf', 0.3),
            ('short', 0.1),
        ]
        
        q_type = random.choices([qt[0] for qt in question_types], 
                              weights=[qt[1] for qt in question_types])[0]
        
        if q_type == 'mcq':
            # Simple MCQ generation
            question = f"What is correct about: {sentence}?"
            options = [
                "It is a fundamental concept",
                "It is commonly misunderstood",
                "It is essential for understanding",
                "All of the above"
            ]
            return {
                'type': 'mcq',
                'question': question,
                'options': options,
                'correct_answer': 'D',
            }
        
        elif q_type == 'tf':
            # True/False with slight modification
            if random.random() > 0.5:
                # Make it true
                question = sentence
                is_true = True
            else:
                # Make it false by modifying
                words = sentence.split()
                if len(words) > 3:
                    # Replace a random word to make false
                    idx = random.randint(0, len(words)-1)
                    words[idx] = "incorrectly"
                    question = ' '.join(words)
                    is_true = False
                else:
                    question = sentence + " (False Version)"
                    is_true = False
            
            return {
                'type': 'tf',
                'question': f"True or False: {question}",
                'is_true': is_true,
            }
        
        else:  # short answer
            question = f"Explain: {sentence}"
            keywords = [word.lower() for word in sentence.split() 
                       if len(word) > 4 and word.isalpha()][:5]
            
            return {
                'type': 'short',
                'question': question,
                'keywords': keywords,
            }