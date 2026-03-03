import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords
from transformers import pipeline
import re
from typing import List, Dict
import warnings

warnings.filterwarnings('ignore')

# Download NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

class AINoteProcessor:
    def __init__(self):
        self.summarizer = None
        self.qa_generator = None
        self.stop_words = set(stopwords.words('english'))
        
    def initialize_models(self):
        """Lazy initialization of models"""
        if self.summarizer is None:
            try:
                self.summarizer = pipeline("summarization", model="facebook/bart-large-cnn")
            except:
                self.summarizer = None
        
        if self.qa_generator is None:
            try:
                self.qa_generator = pipeline("text2text-generation", model="mrm8488/t5-base-finetuned-question-generation-ap")
            except:
                self.qa_generator = None
    
    def extract_text_from_file(self, file_path: str) -> str:
        """Extract text from various file types"""
        import PyPDF2
        import docx
        import pptx
        
        text = ""
        ext = file_path.split('.')[-1].lower()
        
        try:
            if ext == 'pdf':
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            
            elif ext in ['docx', 'doc']:
                doc = docx.Document(file_path)
                for para in doc.paragraphs:
                    text += para.text + "\n"
            
            elif ext == 'pptx':
                prs = pptx.Presentation(file_path)
                for slide in prs.slides:
                    for shape in slide.shapes:
                        if hasattr(shape, "text"):
                            text += shape.text + "\n"
            
            elif ext == 'txt':
                with open(file_path, 'r', encoding='utf-8') as file:
                    text = file.read()
        
        except Exception as e:
            print(f"Error extracting text: {e}")
        
        return text
    
    def clean_text(self, text: str) -> str:
        """Clean and preprocess text"""
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep basic punctuation
        text = re.sub(r'[^\w\s.,!?;:]', '', text)
        return text.strip()
    
    def generate_summary(self, text: str, max_length: int = 150) -> str:
        """Generate summary using BART or extractive summarization"""
        self.initialize_models()
        
        if not text or len(text) < 100:
            return "Text too short for summary generation."
        
        try:
            if self.summarizer:
                # Use transformer model
                summary = self.summarizer(text, max_length=max_length, min_length=30, do_sample=False)
                return summary[0]['summary_text']
            else:
                # Fallback to extractive summarization
                return self.extractive_summary(text, max_sentences=5)
        except Exception as e:
            print(f"Summary generation error: {e}")
            return self.extractive_summary(text, max_sentences=5)
    
    def extractive_summary(self, text: str, max_sentences: int = 5) -> str:
        """Extractive summarization using sentence scoring"""
        sentences = sent_tokenize(text)
        if len(sentences) <= max_sentences:
            return ' '.join(sentences)
        
        # Simple frequency-based scoring
        word_freq = {}
        for sentence in sentences:
            for word in word_tokenize(sentence.lower()):
                if word not in self.stop_words and word.isalnum():
                    word_freq[word] = word_freq.get(word, 0) + 1
        
        sentence_scores = {}
        for i, sentence in enumerate(sentences):
            score = 0
            for word in word_tokenize(sentence.lower()):
                if word in word_freq:
                    score += word_freq[word]
            sentence_scores[i] = score / len(word_tokenize(sentence))
        
        # Get top sentences
        top_indices = sorted(sentence_scores, key=sentence_scores.get, reverse=True)[:max_sentences]
        top_indices.sort()  # Maintain original order
        
        return ' '.join([sentences[i] for i in top_indices])
    
    def extract_key_points(self, text: str, num_points: int = 10) -> List[str]:
        """Extract key points from text"""
        sentences = sent_tokenize(text)
        
        # Score sentences
        word_freq = {}
        for sentence in sentences:
            words = [w.lower() for w in word_tokenize(sentence) 
                    if w.lower() not in self.stop_words and w.isalnum()]
            for word in words:
                word_freq[word] = word_freq.get(word, 0) + 1
        
        key_sentences = []
        for sentence in sentences:
            score = 0
            words = [w.lower() for w in word_tokenize(sentence) if w.isalnum()]
            if len(words) < 5:  # Skip very short sentences
                continue
            
            for word in words:
                if word in word_freq:
                    score += word_freq[word]
            
            # Normalize by sentence length
            if words:
                score = score / len(words)
            
            # Check for keywords indicating importance
            importance_keywords = ['important', 'key', 'essential', 'crucial', 
                                 'major', 'primary', 'significant', 'note that',
                                 'remember', 'must', 'should']
            if any(keyword in sentence.lower() for keyword in importance_keywords):
                score *= 1.5
            
            key_sentences.append((sentence, score))
        
        # Get top sentences
        key_sentences.sort(key=lambda x: x[1], reverse=True)
        return [sentence for sentence, _ in key_sentences[:num_points]]
    
    def generate_questions(self, text: str, num_questions: int = 5) -> List[Dict]:
        """Generate important questions from text"""
        self.initialize_models()
        
        questions = []
        key_points = self.extract_key_points(text, num_points=num_questions*2)
        
        try:
            if self.qa_generator:
                for point in key_points[:num_questions]:
                    if len(point.split()) > 10:  # Only process substantial points
                        try:
                            result = self.qa_generator(point, max_length=64, num_return_sequences=1)
                            question = result[0]['generated_text']
                            questions.append({
                                'question': question,
                                'type': 'conceptual'
                            })
                        except:
                            # Fallback to template-based questions
                            questions.append(self.template_based_question(point))
            else:
                for point in key_points[:num_questions]:
                    questions.append(self.template_based_question(point))
        except Exception as e:
            print(f"Question generation error: {e}")
            for point in key_points[:num_questions]:
                questions.append(self.template_based_question(point))
        
        return questions
    
    def template_based_question(self, sentence: str) -> Dict:
        """Generate question using template-based approach"""
        sentence = sentence.strip('.,!?;:')
        words = sentence.split()
        
        if len(words) < 4:
            return {'question': f"What is {sentence}?", 'type': 'definition'}
        
        # Identify potential question focus
        question_types = [
            ("What is", 0.3),
            ("Explain", 0.25),
            ("How does", 0.2),
            ("Why is", 0.15),
            ("Compare and contrast", 0.1)
        ]
        
        import random
        q_type = random.choices([qt[0] for qt in question_types], 
                               weights=[qt[1] for qt in question_types])[0]
        
        return {
            'question': f"{q_type} {sentence}?",
            'type': 'conceptual'
        }
    
    def process_note(self, file_path: str) -> Dict:
        """Process note file and generate all AI content"""
        text = self.extract_text_from_file(file_path)
        if not text:
            return {}
        
        text = self.clean_text(text)
        
        return {
            'summary': self.generate_summary(text),
            'key_points': self.extract_key_points(text),
            'important_questions': self.generate_questions(text)
        }

# Singleton instance
ai_processor = AINoteProcessor()