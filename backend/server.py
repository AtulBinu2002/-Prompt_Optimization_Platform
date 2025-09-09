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
            usage_count INTEGER DEFAULT 0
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
            timestamp TEXT NOT NULL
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
            'updated_at': datetime.now(timezone.utc).isoformat()
        },
        {
            'id': str(uuid.uuid4()),
            'name': 'Code Review Helper',
            'content': 'Review this {language} code and provide feedback on: 1) Code quality 2) Performance 3) Security 4) Best practices. Code: {code}',
            'category': 'Technical',
            'tags': 'code,review,technical',
            'created_at': datetime.now(timezone.utc).isoformat(),
            'updated_at': datetime.now(timezone.utc).isoformat()
        },
        {
            'id': str(uuid.uuid4()),
            'name': 'Email Composer',
            'content': 'Write a {tone} email to {recipient} about {subject}. Keep it {length} and professional.',
            'category': 'Communication',
            'tags': 'email,communication,professional',
            'created_at': datetime.now(timezone.utc).isoformat(),
            'updated_at': datetime.now(timezone.utc).isoformat()
        }
    ]
    
    for template in sample_templates:
        cursor.execute('''
            INSERT OR IGNORE INTO prompt_templates 
            (id, name, content, category, tags, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (template['id'], template['name'], template['content'], 
              template['category'], template['tags'], template['created_at'], template['updated_at']))
    
    db.commit()

# Initialize database on startup
init_database()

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
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class ABTest(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    test_name: str
    prompt_a: str
    prompt_b: str
    results: Dict[str, Any]
    winner: Optional[str] = None
    confidence_score: Optional[float] = None
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

class ABTestCreate(BaseModel):
    test_name: str
    prompt_a: str
    prompt_b: str

class GeneticPromptRequest(BaseModel):
    base_prompt: str
    target_improvements: List[str]
    population_size: int = 5
    generations: int = 3

class PromptEvaluationRequest(BaseModel):
    prompt: str
    test_input: str
    evaluation_criteria: List[str]

# Create FastAPI app
app = FastAPI(title="Prompt Engineering Optimization Platform")

# Create API router
api_router = APIRouter(prefix="/api")

# OpenAI Integration Setup
async def get_llm_chat():
    """Initialize LLM chat with OpenAI"""
    api_key = os.environ.get('EMERGENT_LLM_KEY')
    if not api_key:
        raise HTTPException(status_code=500, detail="EMERGENT_LLM_KEY not found in environment")
    
    chat = LlmChat(
        api_key=api_key,
        session_id=str(uuid.uuid4()),
        system_message="You are an expert prompt engineer."
    ).with_model("openai", "gpt-4o")
    
    return chat

# Genetic Algorithm Functions
def mutate_prompt(prompt: str) -> str:
    """Apply mutation to a prompt"""
    mutations = [
        lambda p: p.replace(".", ". Please be specific."),
        lambda p: f"Carefully {p.lower()}",
        lambda p: f"{p} Provide detailed examples.",
        lambda p: p.replace("you", "you should"),
        lambda p: f"Step by step, {p.lower()}",
        lambda p: f"{p} Format your response clearly.",
    ]
    
    mutation = random.choice(mutations)
    return mutation(prompt)

def crossover_prompts(prompt1: str, prompt2: str) -> str:
    """Create offspring from two parent prompts"""
    words1 = prompt1.split()
    words2 = prompt2.split()
    
    # Random crossover point
    if len(words1) > 1 and len(words2) > 1:
        cross_point1 = random.randint(1, len(words1) - 1)
        cross_point2 = random.randint(1, len(words2) - 1)
        
        offspring = words1[:cross_point1] + words2[cross_point2:]
        return " ".join(offspring)
    
    return prompt1

def evaluate_prompt_fitness(prompt: str, target_improvements: List[str]) -> float:
    """Simple fitness evaluation based on keyword presence"""
    fitness = 0.0
    prompt_lower = prompt.lower()
    
    for improvement in target_improvements:
        if improvement.lower() in prompt_lower:
            fitness += 1.0
    
    # Bonus for length (longer prompts often perform better)
    fitness += len(prompt.split()) * 0.01
    
    return fitness

async def genetic_algorithm(base_prompt: str, target_improvements: List[str], 
                          population_size: int, generations: int) -> List[str]:
    """Run genetic algorithm to evolve prompts"""
    # Initialize population
    population = [base_prompt]
    
    # Create initial population with mutations
    for _ in range(population_size - 1):
        mutated = mutate_prompt(base_prompt)
        population.append(mutated)
    
    for generation in range(generations):
        # Evaluate fitness
        fitness_scores = []
        for prompt in population:
            fitness = evaluate_prompt_fitness(prompt, target_improvements)
            fitness_scores.append((prompt, fitness))
        
        # Sort by fitness
        fitness_scores.sort(key=lambda x: x[1], reverse=True)
        
        # Select top performers
        top_half = fitness_scores[:population_size//2]
        
        # Create next generation
        new_population = [prompt for prompt, _ in top_half]
        
        # Generate offspring through crossover and mutation
        while len(new_population) < population_size:
            parent1 = random.choice(top_half)[0]
            parent2 = random.choice(top_half)[0]
            
            if random.random() < 0.7:  # Crossover probability
                offspring = crossover_prompts(parent1, parent2)
            else:
                offspring = parent1
            
            if random.random() < 0.3:  # Mutation probability
                offspring = mutate_prompt(offspring)
            
            new_population.append(offspring)
        
        population = new_population
    
    # Return best prompts
    final_fitness = [(prompt, evaluate_prompt_fitness(prompt, target_improvements)) 
                     for prompt in population]
    final_fitness.sort(key=lambda x: x[1], reverse=True)
    
    return [prompt for prompt, _ in final_fitness]

# API Routes

@api_router.get("/")
async def root():
    return {"message": "Prompt Engineering Optimization Platform API"}

# Template Management
@api_router.post("/templates", response_model=PromptTemplate)
async def create_template(template: PromptTemplateCreate):
    db = get_db()
    cursor = db.cursor()
    
    new_template = PromptTemplate(**template.dict())
    
    cursor.execute('''
        INSERT INTO prompt_templates (id, name, content, category, tags, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (new_template.id, new_template.name, new_template.content, 
          new_template.category, new_template.tags, new_template.created_at, new_template.updated_at))
    
    db.commit()
    return new_template

@api_router.get("/templates", response_model=List[PromptTemplate])
async def get_templates(category: Optional[str] = None, search: Optional[str] = None):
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
    
    query += " ORDER BY created_at DESC"
    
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

# Genetic Algorithm Endpoint
@api_router.post("/generate-variations")
async def generate_prompt_variations(request: GeneticPromptRequest):
    try:
        start_time = time.time()
        
        variations = await genetic_algorithm(
            request.base_prompt,
            request.target_improvements,
            request.population_size,
            request.generations
        )
        
        execution_time = time.time() - start_time
        
        # Log the request
        db = get_db()
        cursor = db.cursor()
        
        log_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO api_logs (id, endpoint, method, request_data, response_data, 
                                status_code, execution_time, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (log_id, "/generate-variations", "POST", json.dumps(request.dict()), 
              json.dumps({"variations": variations}), 200, execution_time, 
              datetime.now(timezone.utc).isoformat()))
        
        db.commit()
        
        return {
            "variations": variations,
            "execution_time": execution_time,
            "generation_info": {
                "population_size": request.population_size,
                "generations": request.generations,
                "base_prompt": request.base_prompt
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Prompt Evaluation
@api_router.post("/evaluate-prompt")
async def evaluate_prompt(request: PromptEvaluationRequest):
    try:
        start_time = time.time()
        
        # Get LLM chat instance
        chat = await get_llm_chat()
        
        # Create evaluation prompt
        evaluation_prompt = f"""
        Evaluate this prompt based on the following criteria: {', '.join(request.evaluation_criteria)}
        
        Prompt to evaluate: "{request.prompt}"
        Test input: "{request.test_input}"
        
        Provide scores (1-10) for each criterion and overall feedback.
        Format as JSON: {{"scores": {{"criterion1": score, "criterion2": score}}, "overall_score": score, "feedback": "text"}}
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
                "overall_score": 0,
                "feedback": response
            }
        
        # Store performance data
        db = get_db()
        cursor = db.cursor()
        
        performance_id = str(uuid.uuid4())
        cursor.execute('''
            INSERT INTO prompt_performance (id, prompt_text, response_text, quality_score, 
                                          response_time, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (performance_id, request.prompt, response, 
              evaluation_result.get("overall_score", 0), execution_time,
              datetime.now(timezone.utc).isoformat()))
        
        db.commit()
        
        return {
            "evaluation": evaluation_result,
            "execution_time": execution_time,
            "performance_id": performance_id
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# A/B Testing
@api_router.post("/ab-test", response_model=ABTest)
async def create_ab_test(request: ABTestCreate):
    try:
        start_time = time.time()
        
        # Get LLM chat instance
        chat = await get_llm_chat()
        
        # Test both prompts
        test_input = "Compare the effectiveness of these two prompts for clarity and usefulness."
        
        # Test Prompt A
        user_message_a = UserMessage(text=f"{request.prompt_a}\n\nTest input: {test_input}")
        response_a = await chat.send_message(user_message_a)
        
        # Test Prompt B  
        user_message_b = UserMessage(text=f"{request.prompt_b}\n\nTest input: {test_input}")
        response_b = await chat.send_message(user_message_b)
        
        # Simple scoring based on response length and coherence
        score_a = len(response_a.split()) + (10 if "." in response_a else 0)
        score_b = len(response_b.split()) + (10 if "." in response_b else 0)
        
        winner = "A" if score_a > score_b else "B" if score_b > score_a else "Tie"
        confidence = abs(score_a - score_b) / max(score_a, score_b) if max(score_a, score_b) > 0 else 0
        
        results = {
            "prompt_a_response": response_a,
            "prompt_b_response": response_b,
            "score_a": score_a,
            "score_b": score_b,
            "test_input": test_input
        }
        
        execution_time = time.time() - start_time
        
        # Store A/B test
        db = get_db()
        cursor = db.cursor()
        
        ab_test = ABTest(
            test_name=request.test_name,
            prompt_a=request.prompt_a,
            prompt_b=request.prompt_b,
            results=results,
            winner=winner,
            confidence_score=confidence
        )
        
        cursor.execute('''
            INSERT INTO ab_tests (id, test_name, prompt_a, prompt_b, results, winner, 
                                confidence_score, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (ab_test.id, ab_test.test_name, ab_test.prompt_a, ab_test.prompt_b,
              json.dumps(ab_test.results), ab_test.winner, ab_test.confidence_score,
              ab_test.created_at))
        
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

# Performance Analytics
@api_router.get("/analytics/performance")
async def get_performance_analytics():
    db = get_db()
    cursor = db.cursor()
    
    # Get performance stats
    cursor.execute('''
        SELECT 
            COUNT(*) as total_evaluations,
            AVG(quality_score) as avg_quality,
            AVG(response_time) as avg_response_time,
            SUM(token_usage) as total_tokens,
            SUM(cost) as total_cost
        FROM prompt_performance
    ''')
    
    stats = dict(cursor.fetchone())
    
    # Get recent performance data
    cursor.execute('''
        SELECT quality_score, response_time, created_at
        FROM prompt_performance
        ORDER BY created_at DESC
        LIMIT 50
    ''')
    
    recent_data = [dict(row) for row in cursor.fetchall()]
    
    return {
        "stats": stats,
        "recent_data": recent_data
    }

@api_router.get("/analytics/usage")
async def get_usage_analytics():
    db = get_db()
    cursor = db.cursor()
    
    # Get template usage
    cursor.execute('''
        SELECT category, COUNT(*) as count
        FROM prompt_templates
        GROUP BY category
    ''')
    
    category_usage = [dict(row) for row in cursor.fetchall()]
    
    # Get API logs summary
    cursor.execute('''
        SELECT 
            endpoint,
            COUNT(*) as request_count,
            AVG(execution_time) as avg_execution_time
        FROM api_logs
        GROUP BY endpoint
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