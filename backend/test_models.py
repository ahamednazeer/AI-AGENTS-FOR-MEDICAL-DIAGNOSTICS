"""
Model Comparison Test Script
Compares GPT-OSS 120B (with reasoning) vs Llama 3.3 70B for medical diagnostics
"""
import asyncio
import time
import json
import sys
sys.path.insert(0, '.')

from groq import AsyncGroq
from typing import Dict, List, Any
from dataclasses import dataclass
from app.config import get_settings

# Get API key from config
settings = get_settings()

# Test medical cases with known expected diagnoses
TEST_CASES = [
    {
        "name": "Acute MI (Heart Attack)",
        "report": """
        Patient is a 55-year-old male presenting with:
        - Chest pain radiating to left arm and jaw, started 2 hours ago
        - Shortness of breath and diaphoresis
        - History of hypertension and type 2 diabetes
        - Current BP: 150/95 mmHg, HR: 98 bpm
        - ECG shows ST-segment elevation in leads V1-V4
        - Troponin I: 0.45 ng/mL (elevated)
        """,
        "expected_diagnosis": "Acute Myocardial Infarction",
        "expected_icd10": "I21",
        "keywords": ["myocardial infarction", "stemi", "heart attack", "mi", "infarction"]
    },
    {
        "name": "Acute Appendicitis",
        "report": """
        Patient is a 28-year-old female presenting with:
        - Right lower quadrant abdominal pain for 24 hours
        - Pain started around umbilicus and migrated to RLQ
        - Nausea and vomiting, loss of appetite
        - Low-grade fever: 38.2°C
        - Positive McBurney's point tenderness
        - Positive Rovsing's sign
        - WBC: 14,000/μL with left shift
        """,
        "expected_diagnosis": "Acute Appendicitis",
        "expected_icd10": "K35",
        "keywords": ["appendicitis", "appendix"]
    },
    {
        "name": "Ischemic Stroke",
        "report": """
        Patient is a 68-year-old male presenting with:
        - Sudden onset right-sided weakness 3 hours ago
        - Slurred speech and facial droop
        - History of atrial fibrillation, not on anticoagulation
        - BP: 180/100 mmHg
        - NIHSS score: 12
        - CT head: No hemorrhage, early ischemic changes in left MCA territory
        """,
        "expected_diagnosis": "Ischemic Stroke",
        "expected_icd10": "I63",
        "keywords": ["ischemic stroke", "stroke", "cva", "cerebrovascular"]
    }
]

# Model configurations
MODELS = {
    "gpt-oss-120b-reasoning": {
        "model": "openai/gpt-oss-120b",
        "temperature": 0.6,
        "use_reasoning": True,
        "reasoning_effort": "high",
        "reasoning_format": "parsed"
    },
    "llama-3.3-70b": {
        "model": "llama-3.3-70b-versatile",
        "temperature": 0.1,
        "use_reasoning": False
    }
}

SYSTEM_PROMPT = """You are an expert medical diagnostic AI specialist. Analyze the patient report and provide your top diagnosis.

RESPOND IN THIS EXACT JSON FORMAT:
{
    "diagnosis_name": "Primary diagnosis name",
    "icd10_code": "ICD-10 code",
    "confidence": 85,
    "reasoning": "Brief clinical reasoning",
    "severity": "critical/high/moderate/low"
}

Be accurate and specific. This is for clinical decision support."""


@dataclass
class TestResult:
    model_name: str
    case_name: str
    diagnosis: str
    icd10: str
    confidence: float
    reasoning: str
    latency_ms: int
    correct_diagnosis: bool
    correct_icd10: bool
    error: str = None


async def test_model(client: AsyncGroq, model_config: Dict, test_case: Dict) -> TestResult:
    """Test a single model on a test case."""
    model_name = model_config["model"]
    
    start_time = time.time()
    
    try:
        # Build request parameters
        params = {
            "model": model_name,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": test_case["report"]}
            ],
            "temperature": model_config["temperature"],
            "max_completion_tokens": 2048,
        }
        
        # Add reasoning parameters for GPT-OSS models
        if model_config.get("use_reasoning"):
            params["reasoning_effort"] = model_config["reasoning_effort"]
            params["reasoning_format"] = model_config["reasoning_format"]
        else:
            params["max_tokens"] = 2048
        
        response = await client.chat.completions.create(**params)
        
        latency_ms = int((time.time() - start_time) * 1000)
        content = response.choices[0].message.content
        
        # Parse JSON response
        try:
            # Clean up response
            content = content.strip()
            if content.startswith("```json"):
                content = content[7:]
            if content.startswith("```"):
                content = content[3:]
            if content.endswith("```"):
                content = content[:-3]
            
            result = json.loads(content)
            
            # Check accuracy using keywords
            diagnosis = result.get("diagnosis_name", "")
            icd10 = result.get("icd10_code", "")
            diagnosis_lower = diagnosis.lower()
            
            # Check if any keyword matches
            keywords = test_case.get("keywords", [test_case["expected_diagnosis"].lower()])
            correct_diagnosis = any(kw in diagnosis_lower for kw in keywords)
            correct_icd10 = test_case["expected_icd10"] in icd10
            
            return TestResult(
                model_name=model_name,
                case_name=test_case["name"],
                diagnosis=diagnosis,
                icd10=icd10,
                confidence=result.get("confidence", 0),
                reasoning=result.get("reasoning", "")[:200],
                latency_ms=latency_ms,
                correct_diagnosis=correct_diagnosis,
                correct_icd10=correct_icd10
            )
            
        except json.JSONDecodeError:
            return TestResult(
                model_name=model_name,
                case_name=test_case["name"],
                diagnosis="PARSE_ERROR",
                icd10="",
                confidence=0,
                reasoning=content[:200],
                latency_ms=latency_ms,
                correct_diagnosis=False,
                correct_icd10=False,
                error="Failed to parse JSON response"
            )
            
    except Exception as e:
        latency_ms = int((time.time() - start_time) * 1000)
        return TestResult(
            model_name=model_name,
            case_name=test_case["name"],
            diagnosis="ERROR",
            icd10="",
            confidence=0,
            reasoning=str(e)[:200],
            latency_ms=latency_ms,
            correct_diagnosis=False,
            correct_icd10=False,
            error=str(e)
        )


async def run_comparison():
    """Run the full model comparison."""
    api_key = settings.groq_api_key
    if not api_key:
        print("❌ ERROR: GROQ_API_KEY not set in .env file")
        return
    
    client = AsyncGroq(api_key=api_key)
    
    print("=" * 80)
    print("🏥 MEDICAL DIAGNOSTICS MODEL COMPARISON")
    print("=" * 80)
    print(f"\nTesting {len(TEST_CASES)} medical cases with {len(MODELS)} models...\n")
    
    results: Dict[str, List[TestResult]] = {name: [] for name in MODELS}
    
    for test_case in TEST_CASES:
        print(f"\n📋 Test Case: {test_case['name']}")
        print(f"   Expected: {test_case['expected_diagnosis']} ({test_case['expected_icd10']})")
        print("-" * 60)
        
        for model_name, model_config in MODELS.items():
            result = await test_model(client, model_config, test_case)
            results[model_name].append(result)
            
            status = "✅" if result.correct_diagnosis else "❌"
            icd_status = "✓" if result.correct_icd10 else "✗"
            
            print(f"\n   🤖 {model_name}:")
            print(f"      {status} Diagnosis: {result.diagnosis}")
            print(f"      {icd_status} ICD-10: {result.icd10}")
            print(f"      📊 Confidence: {result.confidence}%")
            print(f"      ⏱️  Latency: {result.latency_ms}ms")
            if result.error:
                print(f"      ⚠️  Error: {result.error}")
    
    # Summary
    print("\n" + "=" * 80)
    print("📊 SUMMARY RESULTS")
    print("=" * 80)
    
    for model_name in MODELS:
        model_results = results[model_name]
        correct = sum(1 for r in model_results if r.correct_diagnosis)
        icd_correct = sum(1 for r in model_results if r.correct_icd10)
        avg_latency = sum(r.latency_ms for r in model_results) // len(model_results)
        avg_confidence = sum(r.confidence for r in model_results) / len(model_results)
        
        print(f"\n🤖 {model_name}:")
        print(f"   Diagnosis Accuracy: {correct}/{len(model_results)} ({correct/len(model_results)*100:.0f}%)")
        print(f"   ICD-10 Accuracy:    {icd_correct}/{len(model_results)} ({icd_correct/len(model_results)*100:.0f}%)")
        print(f"   Avg Confidence:     {avg_confidence:.1f}%")
        print(f"   Avg Latency:        {avg_latency}ms")
    
    # Recommendation
    print("\n" + "=" * 80)
    print("🏆 RECOMMENDATION")
    print("=" * 80)
    
    gpt_results = results["gpt-oss-120b-reasoning"]
    llama_results = results["llama-3.3-70b"]
    
    gpt_accuracy = sum(1 for r in gpt_results if r.correct_diagnosis) / len(gpt_results)
    llama_accuracy = sum(1 for r in llama_results if r.correct_diagnosis) / len(llama_results)
    
    if gpt_accuracy > llama_accuracy:
        print("\n✅ GPT-OSS 120B (with reasoning) is RECOMMENDED for this project")
        print("   Better diagnostic accuracy with explicit reasoning chains")
    elif llama_accuracy > gpt_accuracy:
        print("\n✅ Llama 3.3 70B is RECOMMENDED for this project")
        print("   Better accuracy with faster inference")
    else:
        print("\n⚖️  Both models perform equally on these test cases")
        print("   Consider using GPT-OSS 120B for complex cases requiring detailed reasoning")
    
    print("\n")


if __name__ == "__main__":
    asyncio.run(run_comparison())
