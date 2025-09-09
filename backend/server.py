from fastapi import FastAPI, APIRouter, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import os
import logging
import sqlite3
import json
import uuid
import asyncio
import random
import time
from datetime import datetime, timezone
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from emergentintegrations.llm.chat import LlmChat, UserMessage

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# SQLite Database Setup
DB_PATH = ":memory:"  # In-memory database as requested
db_connection = None

def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect(DB_PATH, check_same_thread=False)
        db_connection.row_factory = sqlite3.Row
        init_database()
    return db_connection

def init_database():
    """Initialize SQLite database with required tables"""
    db = get_db()
    cursor = db.cursor()
    
    # Prompt templates table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prompt_templates (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            content TEXT NOT NULL,
            category TEXT NOT NULL,
            tags TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            usage_count INTEGER DEFAULT 0,
            is_optimized BOOLEAN DEFAULT FALSE,
            optimization_score REAL DEFAULT 0.0,
            model_used TEXT,
            optimization_method TEXT
        )
    ''')
    
    # Prompt performance data
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS prompt_performance (
            id TEXT PRIMARY KEY,
            template_id TEXT,
            prompt_text TEXT NOT NULL,
            response_text TEXT NOT NULL,
            quality_score REAL,
            token_usage INTEGER,
            response_time REAL,
            cost REAL,
            user_feedback INTEGER,
            model_used TEXT NOT NULL,
            evaluation_criteria TEXT,
            created_at TEXT NOT NULL,
            FOREIGN KEY (template_id) REFERENCES prompt_templates (id)
        )
    ''')
    
    # A/B test results
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ab_tests (
            id TEXT PRIMARY KEY,
            test_name TEXT NOT NULL,
            prompt_a TEXT NOT NULL,
            prompt_b TEXT NOT NULL,
            results TEXT NOT NULL,
            winner TEXT,
            confidence_score REAL,
            model_used TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    ''')
    
    # API request logs
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS api_logs (
            id TEXT PRIMARY KEY,
            endpoint TEXT NOT NULL,
            method TEXT NOT NULL,
            request_data TEXT,
            response_data TEXT,
            status_code INTEGER,
            execution_time REAL,
            token_usage INTEGER,
            cost REAL,
            model_used TEXT,
            timestamp TEXT NOT NULL
        )
    ''')
    
    # Model performance tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS model_performance (
            id TEXT PRIMARY KEY,
            model_name TEXT NOT NULL,
            provider TEXT NOT NULL,
            total_requests INTEGER DEFAULT 0,
            avg_response_time REAL DEFAULT 0.0,
            avg_quality_score REAL DEFAULT 0.0,
            total_cost REAL DEFAULT 0.0,
            success_rate REAL DEFAULT 0.0,
            last_used TEXT,
            created_at TEXT NOT NULL
        )
    ''')
    
    db.commit()
    
    # Insert sample data
    insert_sample_data()

def insert_sample_data():
    """Insert sample prompt templates for testing"""
    db = get_db()
    cursor = db.cursor()
    
    sample_templates = [
        {
            'id': str(uuid.uuid4()),
            'name': 'Creative Writing Assistant',
            'content': 'You are a creative writing assistant. Help the user write {content_type} about {topic}. Make it {tone} and {length}.',
            'category': 'Creative',
            'tags': 'writing,creative,assistant',
            'created_at': datetime.now(timezone.utc).isoformat(),
            'updated_at': datetime.now(timezone.utc).isoformat(),
            'is_optimized': False,
            'optimization_score': 0.0
        },
        {
            'id': str(uuid.uuid4()),
            'name': 'Code Review Helper',
            'content': 'Review this {language} code and provide feedback on: 1) Code quality 2) Performance 3) Security 4) Best practices. Code: {code}',
            'category': 'Technical',
            'tags': 'code,review,technical',
            'created_at': datetime.now(timezone.utc).isoformat(),
            'updated_at': datetime.now(timezone.utc).isoformat(),
            'is_optimized': False,
            'optimization_score': 0.0
        },
        {
            'id': str(uuid.uuid4()),
            'name': 'Email Composer',
            'content': 'Write a {tone} email to {recipient} about {subject}. Keep it {length} and professional.',
            'category': 'Communication',
            'tags': 'email,communication,professional',
            'created_at': datetime.now(timezone.utc).isoformat(),
            'updated_at': datetime.now(timezone.utc).isoformat(),
            'is_optimized': False,
            'optimization_score': 0.0
        }
    ]
    
    for template in sample_templates:
        cursor.execute('''
            INSERT OR IGNORE INTO prompt_templates 
            (id, name, content, category, tags, created_at, updated_at, is_optimized, optimization_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (template['id'], template['name'], template['content'], 
              template['category'], template['tags'], template['created_at'], 
              template['updated_at'], template['is_optimized'], template['optimization_score']))
    
    # Insert sample model performance data
    sample_models = [
        {
            'id': str(uuid.uuid4()),
            'model_name': 'gpt-4o',
            'provider': 'openai',
            'total_requests': 0,
            'avg_response_time': 0.0,
            'avg_quality_score': 0.0,
            'total_cost': 0.0,
            'success_rate': 0.0,
            'created_at': datetime.now(timezone.utc).isoformat()
        },
        {
            'id': str(uuid.uuid4()),
            'model_name': 'claude-3-7-sonnet-20250219',
            'provider': 'anthropic',
            'total_requests': 0,
            'avg_response_time': 0.0,
            'avg_quality_score': 0.0,
            'total_cost': 0.0,
            'success_rate': 0.0,
            'created_at': datetime.now(timezone.utc).isoformat()
        },
        {
            'id': str(uuid.uuid4()),
            'model_name': 'gemini-2.0-flash',
            'provider': 'gemini',
            'total_requests': 0,
            'avg_response_time': 0.0,
            'avg_quality_score': 0.0,
            'total_cost': 0.0,
            'success_rate': 0.0,
            'created_at': datetime.now(timezone.utc).isoformat()
        }
    ]
    
    for model in sample_models:
        cursor.execute('''
            INSERT OR IGNORE INTO model_performance 
            (id, model_name, provider, total_requests, avg_response_time, avg_quality_score, 
             total_cost, success_rate, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (model['id'], model['model_name'], model['provider'], model['total_requests'],
              model['avg_response_time'], model['avg_quality_score'], model['total_cost'],
              model['success_rate'], model['created_at']))
    
    db.commit()

# Initialize database on startup
init_database()

# Available LLM Models
AVAILABLE_MODELS = {
    'openai': ['gpt-4o', 'gpt-4o-mini', 'gpt-5', 'o1', 'o1-mini'],
    'anthropic': ['claude-3-7-sonnet-20250219', 'claude-4-sonnet-20250514', 'claude-4-opus-20250514'],
    'gemini': ['gemini-2.0-flash', 'gemini-2.5-pro', 'gemini-2.5-flash']
}

# Pydantic Models
class PromptTemplate(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    content: str
    category: str
    tags: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    updated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    usage_count: int = 0
    is_optimized: bool = False
    optimization_score: float = 0.0
    model_used: Optional[str] = None
    optimization_method: Optional[str] = None

class PromptTemplateCreate(BaseModel):
    name: str
    content: str
    category: str
    tags: str

class PromptPerformance(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    template_id: Optional[str] = None
    prompt_text: str
    response_text: str
    quality_score: Optional[float] = None
    token_usage: Optional[int] = None
    response_time: Optional[float] = None
    cost: Optional[float] = None
    user_feedback: Optional[int] = None
    model_used: str
    evaluation_criteria: Optional[str] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class ABTest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    test_name: str
    prompt_a: str
    prompt_b: str
    results: Dict[str, Any]
    winner: Optional[str] = None
    confidence_score: Optional[float] = None
    model_used: str
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class ABTestCreate(BaseModel):
    test_name: str
    prompt_a: str
    prompt_b: str
    model_provider: str = "openai"
    model_name: str = "gpt-4o"

class GeneticPromptRequest(BaseModel):
    base_prompt: str
    target_improvements: List[str]
    population_size: int = 5
    generations: int = 3
    model_provider: str = "openai"
    model_name: str = "gpt-4o"

class PromptEvaluationRequest(BaseModel):
    prompt: str
    test_input: str
    evaluation_criteria: List[str]
    model_provider: str = "openai"
    model_name: str = "gpt-4o"

class ModelPerformance(BaseModel):
    model_name: str
    provider: str
    total_requests: int
    avg_response_time: float
    avg_quality_score: float
    total_cost: float
    success_rate: float

# Create FastAPI app
app = FastAPI(title="Prompt Engineering Optimization Platform")

# Create API router
api_router = APIRouter(prefix="/api")

# LLM Integration Setup
async def get_llm_chat(provider: str = "openai", model: str = "gpt-4o"):
    """Initialize LLM chat with specified provider and model"""
    api_key = os.environ.get('EMERGENT_LLM_KEY')
    if not api_key:
        raise HTTPException(status_code=500, detail="EMERGENT_LLM_KEY not found in environment")
    
    chat = LlmChat(
        api_key=api_key,
        session_id=str(uuid.uuid4()),
        system_message="You are an expert prompt engineer and AI assistant."
    ).with_model(provider, model)
    
    return chat

async def update_model_performance(model_name: str, provider: str, response_time: float, 
                                 quality_score: float = None, success: bool = True):
    """Update model performance statistics"""
    db = get_db()
    cursor = db.cursor()
    
    # Get current stats
    cursor.execute('''
        SELECT * FROM model_performance WHERE model_name = ? AND provider = ?
    ''', (model_name, provider))
    
    existing = cursor.fetchone()
    
    if existing:
        # Update existing record
        total_requests = existing['total_requests'] + 1
        new_avg_response_time = ((existing['avg_response_time'] * existing['total_requests']) + response_time) / total_requests
        
        new_avg_quality_score = existing['avg_quality_score']
        if quality_score is not None:
            new_avg_quality_score = ((existing['avg_quality_score'] * existing['total_requests']) + quality_score) / total_requests
        
        success_count = existing['success_rate'] * existing['total_requests']
        if success:
            success_count += 1
        new_success_rate = success_count / total_requests
        
        cursor.execute('''
            UPDATE model_performance 
            SET total_requests = ?, avg_response_time = ?, avg_quality_score = ?, 
                success_rate = ?, last_used = ?
            WHERE model_name = ? AND provider = ?
        ''', (total_requests, new_avg_response_time, new_avg_quality_score, 
              new_success_rate, datetime.now(timezone.utc).isoformat(), model_name, provider))
    else:
        # Create new record
        cursor.execute('''
            INSERT INTO model_performance 
            (id, model_name, provider, total_requests, avg_response_time, avg_quality_score, 
             success_rate, last_used, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (str(uuid.uuid4()), model_name, provider, 1, response_time, 
              quality_score or 0.0, 1.0 if success else 0.0, 
              datetime.now(timezone.utc).isoformat(), datetime.now(timezone.utc).isoformat()))
    
    db.commit()

# Enhanced Genetic Algorithm Functions
async def evaluate_prompt_with_llm(prompt: str, criteria: List[str], provider: str, model: str) -> float:
    """Evaluate prompt quality using LLM"""
    try:
        chat = await get_llm_chat(provider, model)
        
        evaluation_prompt = f"""
        Please evaluate this prompt based on the following criteria: {', '.join(criteria)}
        
        Prompt to evaluate: "{prompt}"
        
        Rate the prompt on a scale of 1-10 for each criterion and provide an overall score.
        Respond with only a JSON object in this format:
        {{"overall_score": 8.5, "detailed_scores": {{"clarity": 9, "specificity": 8, "effectiveness": 8}}}}
        """
        
        user_message = UserMessage(text=evaluation_prompt)
        response = await chat.send_message(user_message)
        
        try:
            evaluation = json.loads(response)
            return evaluation.get("overall_score", 5.0)
        except json.JSONDecodeError:
            # Fallback to simple scoring if JSON parsing fails
            return len(prompt.split()) * 0.1 % 10  # Simple length-based scoring
            
    except Exception as e:
        # Fallback scoring method
        return evaluate_prompt_fitness(prompt, criteria)

def mutate_prompt(prompt: str) -> str:
    """Apply mutation to a prompt with more sophisticated techniques"""
    mutations = [
        lambda p: p.replace(".", ". Please be specific and detailed."),
        lambda p: f"Carefully and thoughtfully {p.lower()}",
        lambda p: f"{p} Provide comprehensive examples and explanations.",
        lambda p: p.replace("you", "you should carefully"),
        lambda p: f"Step by step, methodically {p.lower()}",
        lambda p: f"{p} Format your response clearly with proper structure.",
        lambda p: f"As an expert, {p.lower()}",
        lambda p: f"{p} Consider multiple perspectives and provide nuanced insights.",
        lambda p: p.replace("write", "create a comprehensive and well-structured"),
        lambda p: f"{p} Ensure accuracy and provide supporting evidence where applicable."
    ]
    
    # Apply 1-2 mutations randomly
    num_mutations = random.randint(1, 2)
    result = prompt
    
    for _ in range(num_mutations):
        mutation = random.choice(mutations)
        result = mutation(result)
    
    return result

def crossover_prompts(prompt1: str, prompt2: str) -> str:
    """Create offspring from two parent prompts with advanced crossover"""
    words1 = prompt1.split()
    words2 = prompt2.split()
    
    if len(words1) > 2 and len(words2) > 2:
        # Multiple crossover points
        cross_point1 = random.randint(1, len(words1) - 1)
        cross_point2 = random.randint(1, len(words2) - 1)
        
        # Different crossover strategies
        strategy = random.choice(['simple', 'interleave', 'blend'])
        
        if strategy == 'simple':
            offspring = words1[:cross_point1] + words2[cross_point2:]
        elif strategy == 'interleave':
            # Interleave words from both prompts
            max_len = max(len(words1), len(words2))
            offspring = []
            for i in range(max_len):
                if i < len(words1) and i % 2 == 0:
                    offspring.append(words1[i])
                elif i < len(words2):
                    offspring.append(words2[i])
        else:  # blend
            # Take random words from both prompts
            all_words = words1 + words2
            offspring = random.sample(all_words, min(len(all_words), max(len(words1), len(words2))))
        
        return " ".join(offspring)
    
    return prompt1

def evaluate_prompt_fitness(prompt: str, target_improvements: List[str]) -> float:
    """Enhanced fitness evaluation"""
    fitness = 0.0
    prompt_lower = prompt.lower()
    
    # Check for target improvements
    for improvement in target_improvements:
        if improvement.lower() in prompt_lower:
            fitness += 2.0  # Higher weight for direct matches
    
    # Bonus for length and complexity
    word_count = len(prompt.split())
    fitness += min(word_count * 0.05, 3.0)  # Cap the length bonus
    
    # Bonus for question words (more engaging)
    question_words = ['what', 'how', 'why', 'when', 'where', 'which']
    for qword in question_words:
        if qword in prompt_lower:
            fitness += 0.5
    
    # Bonus for action words
    action_words = ['analyze', 'create', 'develop', 'explain', 'describe', 'provide', 'generate']
    for aword in action_words:
        if aword in prompt_lower:
            fitness += 0.3
    
    # Penalty for repetition
    words = prompt_lower.split()
    unique_words = set(words)
    if len(words) > 0:
        repetition_penalty = (len(words) - len(unique_words)) * 0.1
        fitness -= repetition_penalty
    
    return max(fitness, 0.1)  # Ensure minimum fitness

async def genetic_algorithm_with_evaluation(base_prompt: str, target_improvements: List[str], 
                                          population_size: int, generations: int,
                                          provider: str, model: str) -> List[Dict[str, Any]]:
    """Enhanced genetic algorithm with LLM evaluation"""
    # Initialize population
    population = [base_prompt]
    
    # Create initial population with mutations
    for _ in range(population_size - 1):
        mutated = mutate_prompt(base_prompt)
        population.append(mutated)
    
    for generation in range(generations):
        # Evaluate fitness with both heuristic and LLM scoring
        fitness_scores = []
        for prompt in population:
            heuristic_score = evaluate_prompt_fitness(prompt, target_improvements)
            
            # For efficiency, only use LLM evaluation for top candidates in later generations
            if generation >= generations - 1:  # Only in final generation
                try:
                    llm_score = await evaluate_prompt_with_llm(prompt, target_improvements, provider, model)
                    combined_score = (heuristic_score * 0.3) + (llm_score * 0.7)
                except:
                    combined_score = heuristic_score
            else:
                combined_score = heuristic_score
            
            fitness_scores.append((prompt, combined_score))
        
        # Sort by fitness
        fitness_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Select top performers (elitism)
        elite_size = max(1, population_size // 4)
        elite = [prompt for prompt, _ in fitness_scores[:elite_size]]
        
        # Create next generation
        new_population = elite.copy()
        
        # Generate offspring through crossover and mutation
        while len(new_population) < population_size:
            if len(elite) > 1:
                parent1 = random.choice(elite)
                parent2 = random.choice(elite)
                
                if random.random() < 0.7:  # Crossover probability
                    offspring = crossover_prompts(parent1, parent2)
                else:
                    offspring = parent1
                
                if random.random() < 0.4:  # Mutation probability
                    offspring = mutate_prompt(offspring)
                
                new_population.append(offspring)
            else:
                # If not enough elite, mutate the best
                offspring = mutate_prompt(elite[0])
                new_population.append(offspring)
        
        population = new_population
    
    # Final evaluation with detailed scoring
    final_results = []
    for i, prompt in enumerate(population):
        heuristic_score = evaluate_prompt_fitness(prompt, target_improvements)
        
        try:
            llm_score = await evaluate_prompt_with_llm(prompt, target_improvements, provider, model)
            combined_score = (heuristic_score * 0.3) + (llm_score * 0.7)
        except:
            llm_score = heuristic_score
            combined_score = heuristic_score
        
        final_results.append({
            'prompt': prompt,
            'evaluation_score': round(combined_score, 2),
            'heuristic_score': round(heuristic_score, 2),
            'llm_score': round(llm_score, 2),
            'rank': i + 1
        })
    
    # Sort by evaluation score
    final_results.sort(key=lambda x: x['evaluation_score'], reverse=True)
    
    # Update ranks after sorting
    for i, result in enumerate(final_results):
        result['rank'] = i + 1
    
    return final_results

# API Routes

@api_router.get("/")
async def root():
    return {"message": "Prompt Engineering Optimization Platform API"}

# Available Models Endpoint
@api_router.get("/models")
async def get_available_models():
    return {"models": AVAILABLE_MODELS}

# Model Performance Analytics
@api_router.get("/analytics/models", response_model=List[ModelPerformance])
async def get_model_performance():
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute('''
        SELECT model_name, provider, total_requests, avg_response_time, 
               avg_quality_score, total_cost, success_rate
        FROM model_performance
        ORDER BY total_requests DESC
    ''')
    
    models = []
    for row in cursor.fetchall():
        models.append(ModelPerformance(**dict(row)))
    
    return models

# Template Management
@api_router.post("/templates", response_model=PromptTemplate)
async def create_template(template: PromptTemplateCreate):
    db = get_db()
    cursor = db.cursor()
    
    new_template = PromptTemplate(**template.dict())
    
    cursor.execute('''
        INSERT INTO prompt_templates (id, name, content, category, tags, created_at, updated_at,
                                    is_optimized, optimization_score)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (new_template.id, new_template.name, new_template.content, 
          new_template.category, new_template.tags, new_template.created_at, 
          new_template.updated_at, new_template.is_optimized, new_template.optimization_score))
    
    db.commit()
    return new_template

@api_router.get("/templates", response_model=List[PromptTemplate])
async def get_templates(category: Optional[str] = None, search: Optional[str] = None, 
                       optimized_only: Optional[bool] = False):
    db = get_db()
    cursor = db.cursor()
    
    query = "SELECT * FROM prompt_templates WHERE 1=1"
    params = []
    
    if category:
        query += " AND category = ?"
        params.append(category)
    
    if search:
        query += " AND (name LIKE ? OR content LIKE ? OR tags LIKE ?)"
        search_term = f"%{search}%"
        params.extend([search_term, search_term, search_term])
    
    if optimized_only:
        query += " AND is_optimized = 1"
    
    query += " ORDER BY optimization_score DESC, created_at DESC"
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    
    templates = []
    for row in rows:
        template_dict = dict(row)
        templates.append(PromptTemplate(**template_dict))
    
    return templates

@api_router.get("/templates/{template_id}", response_model=PromptTemplate)
async def get_template(template_id: str):
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("SELECT * FROM prompt_templates WHERE id = ?", (template_id,))
    row = cursor.fetchone()
    
    if not row:
        raise HTTPException(status_code=404, detail="Template not found")
    
    return PromptTemplate(**dict(row))

# Enhanced Genetic Algorithm Endpoint
@api_router.post("/generate-variations")
async def generate_prompt_variations(request: GeneticPromptRequest):
    try:
        start_time = time.time()
        
        # Validate model selection
        if request.model_provider not in AVAILABLE_MODELS:
            raise HTTPException(status_code=400, detail="Invalid model provider")
        
        if request.model_name not in AVAILABLE_MODELS[request.model_provider]:
            raise HTTPException(status_code=400, detail="Invalid model name for provider")
        
        variations = await genetic_algorithm_with_evaluation(
            request.base_prompt,
            request.target_improvements,
            request.population_size,
            request.generations,
            request.model_provider,
            request.model_name
        )
        
        execution_time = time.time() - start_time
        
        # Update model performance
        avg_score = sum(v['evaluation_score'] for v in variations) / len(variations) if variations else 0
        await update_model_performance(request.model_name, request.model_provider, execution_time, avg_score)
        
        # Store best variation as optimized template
        if variations:
            best_variation = variations[0]
            db = get_db()
            cursor = db.cursor()
            
            template_id = str(uuid.uuid4())
            cursor.execute('''
                INSERT INTO prompt_templates 
                (id, name, content, category, tags, created_at, updated_at, is_optimized, 
                 optimization_score, model_used, optimization_method)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (template_id, f"Optimized: {request.base_prompt[:50]}...", 
                  best_variation['prompt'], "Optimized", 
                  ",".join(request.target_improvements), datetime.now(timezone.utc).isoformat(),
                  datetime.now(timezone.utc).isoformat(), True, best_variation['evaluation_score'],
                  f"{request.model_provider}:{request.model_name}", "genetic_algorithm"))
            
            db.commit()
        
        # Log the request
        db = get_db()
        cursor = db.cursor()
        
        log_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO api_logs (id, endpoint, method, request_data, response_data, 
                                status_code, execution_time, model_used, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (log_id, "/generate-variations", "POST", json.dumps(request.dict()), 
              json.dumps({"variations": [v['prompt'] for v in variations]}), 200, execution_time,
              f"{request.model_provider}:{request.model_name}", datetime.now(timezone.utc).isoformat()))
        
        db.commit()
        
        return {
            "variations": variations,
            "execution_time": execution_time,
            "model_used": f"{request.model_provider}:{request.model_name}",
            "generation_info": {
                "population_size": request.population_size,
                "generations": request.generations,
                "base_prompt": request.base_prompt,
                "target_improvements": request.target_improvements
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Enhanced Prompt Evaluation
@api_router.post("/evaluate-prompt")
async def evaluate_prompt(request: PromptEvaluationRequest):
    try:
        start_time = time.time()
        
        # Validate model selection
        if request.model_provider not in AVAILABLE_MODELS:
            raise HTTPException(status_code=400, detail="Invalid model provider")
        
        if request.model_name not in AVAILABLE_MODELS[request.model_provider]:
            raise HTTPException(status_code=400, detail="Invalid model name for provider")
        
        # Get LLM chat instance
        chat = await get_llm_chat(request.model_provider, request.model_name)
        
        # Create evaluation prompt
        evaluation_prompt = f"""
        Evaluate this prompt based on the following criteria: {', '.join(request.evaluation_criteria)}
        
        Prompt to evaluate: "{request.prompt}"
        Test input: "{request.test_input}"
        
        Provide scores (1-10) for each criterion and overall feedback.
        Format as JSON: {{"scores": {{"criterion1": score, "criterion2": score}}, "overall_score": score, "feedback": "text", "suggestions": ["suggestion1", "suggestion2"]}}
        """
        
        # Get evaluation from LLM
        user_message = UserMessage(text=evaluation_prompt)
        response = await chat.send_message(user_message)
        
        execution_time = time.time() - start_time
        
        # Try to parse JSON response
        try:
            evaluation_result = json.loads(response)
        except json.JSONDecodeError:
            evaluation_result = {
                "scores": {},
                "overall_score": 5.0,
                "feedback": response,
                "suggestions": []
            }
        
        # Update model performance
        await update_model_performance(request.model_name, request.model_provider, 
                                     execution_time, evaluation_result.get("overall_score", 5.0))
        
        # Store performance data
        db = get_db()
        cursor = db.cursor()
        
        performance_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO prompt_performance (id, prompt_text, response_text, quality_score, 
                                          response_time, model_used, evaluation_criteria, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (performance_id, request.prompt, response, 
              evaluation_result.get("overall_score", 5.0), execution_time,
              f"{request.model_provider}:{request.model_name}",
              ",".join(request.evaluation_criteria), datetime.now(timezone.utc).isoformat()))
        
        db.commit()
        
        return {
            "evaluation": evaluation_result,
            "execution_time": execution_time,
            "model_used": f"{request.model_provider}:{request.model_name}",
            "performance_id": performance_id
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Enhanced A/B Testing
@api_router.post("/ab-test", response_model=ABTest)
async def create_ab_test(request: ABTestCreate):
    try:
        start_time = time.time()
        
        # Validate model selection
        if request.model_provider not in AVAILABLE_MODELS:
            raise HTTPException(status_code=400, detail="Invalid model provider")
        
        if request.model_name not in AVAILABLE_MODELS[request.model_provider]:
            raise HTTPException(status_code=400, detail="Invalid model name for provider")
        
        # Get LLM chat instance
        chat = await get_llm_chat(request.model_provider, request.model_name)
        
        # Test both prompts
        test_input = "Evaluate these prompts for effectiveness, clarity, and engagement."
        
        # Test Prompt A
        user_message_a = UserMessage(text=f"{request.prompt_a}\n\nTest context: {test_input}")
        response_a = await chat.send_message(user_message_a)
        
        # Test Prompt B  
        user_message_b = UserMessage(text=f"{request.prompt_b}\n\nTest context: {test_input}")
        response_b = await chat.send_message(user_message_b)
        
        # Enhanced scoring based on multiple factors
        score_a = (
            len(response_a.split()) * 0.1 +  # Length factor
            response_a.count('.') * 2 +      # Structure factor
            response_a.count('?') * 1.5 +    # Engagement factor
            (10 if any(word in response_a.lower() for word in ['specific', 'clear', 'detailed']) else 0)
        )
        
        score_b = (
            len(response_b.split()) * 0.1 +
            response_b.count('.') * 2 +
            response_b.count('?') * 1.5 +
            (10 if any(word in response_b.lower() for word in ['specific', 'clear', 'detailed']) else 0)
        )
        
        winner = "A" if score_a > score_b else "B" if score_b > score_a else "Tie"
        confidence = abs(score_a - score_b) / max(score_a, score_b) if max(score_a, score_b) > 0 else 0
        
        results = {
            "prompt_a_response": response_a,
            "prompt_b_response": response_b,
            "score_a": round(score_a, 2),
            "score_b": round(score_b, 2),
            "test_input": test_input,
            "analysis": {
                "length_comparison": f"A: {len(response_a.split())} words, B: {len(response_b.split())} words",
                "structure_comparison": f"A: {response_a.count('.')} sentences, B: {response_b.count('.')} sentences"
            }
        }
        
        execution_time = time.time() - start_time
        
        # Update model performance
        avg_score = (score_a + score_b) / 2
        await update_model_performance(request.model_name, request.model_provider, execution_time, avg_score)
        
        # Store A/B test
        db = get_db()
        cursor = db.cursor()
        
        ab_test = ABTest(
            test_name=request.test_name,
            prompt_a=request.prompt_a,
            prompt_b=request.prompt_b,
            results=results,
            winner=winner,
            confidence_score=confidence,
            model_used=f"{request.model_provider}:{request.model_name}"
        )
        
        cursor.execute('''
            INSERT INTO ab_tests (id, test_name, prompt_a, prompt_b, results, winner, 
                                confidence_score, model_used, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (ab_test.id, ab_test.test_name, ab_test.prompt_a, ab_test.prompt_b,
              json.dumps(ab_test.results), ab_test.winner, ab_test.confidence_score,
              ab_test.model_used, ab_test.created_at))
        
        db.commit()
        
        return ab_test
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@api_router.get("/ab-tests", response_model=List[ABTest])
async def get_ab_tests():
    db = get_db()
    cursor = db.cursor()
    
    cursor.execute("SELECT * FROM ab_tests ORDER BY created_at DESC")
    rows = cursor.fetchall()
    
    tests = []
    for row in rows:
        test_dict = dict(row)
        test_dict['results'] = json.loads(test_dict['results'])
        tests.append(ABTest(**test_dict))
    
    return tests

# Enhanced Performance Analytics
@api_router.get("/analytics/performance")
async def get_performance_analytics():
    db = get_db()
    cursor = db.cursor()
    
    # Get performance stats by model
    cursor.execute('''
        SELECT 
            model_used,
            COUNT(*) as total_evaluations,
            AVG(quality_score) as avg_quality,
            AVG(response_time) as avg_response_time,
            SUM(token_usage) as total_tokens,
            SUM(cost) as total_cost
        FROM prompt_performance
        WHERE model_used IS NOT NULL
        GROUP BY model_used
        ORDER BY total_evaluations DESC
    ''')
    
    model_stats = [dict(row) for row in cursor.fetchall()]
    
    # Get recent performance data
    cursor.execute('''
        SELECT quality_score, response_time, model_used, created_at
        FROM prompt_performance
        ORDER BY created_at DESC
        LIMIT 50
    ''')
    
    recent_data = [dict(row) for row in cursor.fetchall()]
    
    # Get optimization statistics
    cursor.execute('''
        SELECT 
            COUNT(*) as total_templates,
            SUM(CASE WHEN is_optimized = 1 THEN 1 ELSE 0 END) as optimized_templates,
            AVG(optimization_score) as avg_optimization_score
        FROM prompt_templates
    ''')
    
    optimization_stats = dict(cursor.fetchone())
    
    return {
        "model_stats": model_stats,
        "recent_data": recent_data,
        "optimization_stats": optimization_stats
    }

@api_router.get("/analytics/usage")
async def get_usage_analytics():
    db = get_db()
    cursor = db.cursor()
    
    # Get template usage by category
    cursor.execute('''
        SELECT category, COUNT(*) as count, AVG(optimization_score) as avg_score
        FROM prompt_templates
        GROUP BY category
        ORDER BY count DESC
    ''')
    
    category_usage = [dict(row) for row in cursor.fetchall()]
    
    # Get API endpoint usage
    cursor.execute('''
        SELECT 
            endpoint,
            COUNT(*) as request_count,
            AVG(execution_time) as avg_execution_time,
            model_used
        FROM api_logs
        WHERE model_used IS NOT NULL
        GROUP BY endpoint, model_used
        ORDER BY request_count DESC
    ''')
    
    endpoint_stats = [dict(row) for row in cursor.fetchall()]
    
    return {
        "category_usage": category_usage,
        "endpoint_stats": endpoint_stats
    }

# Include router
app.include_router(api_router)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8001)