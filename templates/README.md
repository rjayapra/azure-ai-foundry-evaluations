# Templates Directory

Production-ready code templates for building robust evaluation pipelines.

## Available Templates

### evaluation_pipeline.py
**Complete evaluation pipeline with all essential features**

Features:
- ✅ Multiple evaluator types (quality, safety, custom)
- ✅ Configurable quality thresholds
- ✅ Automatic quality gate checking
- ✅ Error handling and logging
- ✅ Result persistence (JSON + Markdown report)
- ✅ CLI interface with arguments
- ✅ Environment variable configuration

**Quick Start**:
```bash
# 1. Copy template
cp templates/evaluation_pipeline.py my_evaluation.py

# 2. Create .env file
cp .env.template .env
# Edit .env with your Azure credentials

# 3. Prepare test data
echo '{"query":"Test","response":"Answer","context":"Info"}' > test_data.jsonl

# 4. Run evaluation
python my_evaluation.py --data test_data.jsonl --output results/
```

**Command Line Options**:
```bash
python evaluation_pipeline.py \
  --data test_data.jsonl \           # Path to test data (JSONL)
  --output results/ \                 # Output directory
  --no-safety \                       # Skip safety evaluators (optional)
  --fail-on-quality-gate \            # Exit with error if quality gate fails
  --config custom.env                 # Custom env file (optional)
```

**Customization Guide**:

1. **Adjust Thresholds**:
```python
self.thresholds = {
    "groundedness": 4.5,  # Change from 4.0 to 4.5
    "relevance": 4.0,
    # Add custom thresholds
    "custom_metric": 3.0
}
```

2. **Add Custom Evaluators**:
```python
from my_evaluators import custom_evaluator

def get_evaluators(self, include_safety=True):
    evaluators = {
        "groundedness": GroundednessEvaluator(self.model_config),
        # Add your custom evaluator
        "custom": custom_evaluator
    }
    return evaluators
```

3. **Modify Report Format**:
```python
def generate_report(self, result: Dict, report_path: Path):
    # Customize markdown report format
    # Add charts, visualizations, etc.
    pass
```

## Usage Patterns

### Pattern 1: Local Development

```python
from evaluation_pipeline import EvaluationPipeline

pipeline = EvaluationPipeline()
result = pipeline.run(
    data_path="test_data.jsonl",
    output_dir="results/",
    include_safety=True,
    fail_on_quality_gate=False  # Don't fail during development
)
```

### Pattern 2: CI/CD Integration

```python
# In your CI script
pipeline = EvaluationPipeline()
result = pipeline.run(
    data_path="regression_tests.jsonl",
    output_dir="ci_results/",
    include_safety=True,
    fail_on_quality_gate=True  # Fail CI if quality gate fails
)
```

### Pattern 3: Production Monitoring

```python
# Scheduled monitoring job
import schedule

def run_production_eval():
    # Fetch production samples
    samples = fetch_production_logs(hours=1)
    save_to_jsonl(samples, "prod_samples.jsonl")
    
    # Run evaluation
    pipeline = EvaluationPipeline()
    result = pipeline.run(
        data_path="prod_samples.jsonl",
        output_dir=f"monitoring/{datetime.now().date()}/",
        include_safety=True
    )
    
    # Alert if quality gate fails
    if not result['quality_gate_passed']:
        send_alert()

schedule.every().hour.do(run_production_eval)
```

## Extending the Template

### Add Database Persistence

```python
def save_to_database(self, result: Dict):
    """Save results to database"""
    import sqlite3
    
    conn = sqlite3.connect('evaluations.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO evaluations (timestamp, metrics, passed)
        VALUES (?, ?, ?)
    ''', (
        datetime.now().isoformat(),
        json.dumps(result['metrics']),
        result.get('quality_gate_passed', False)
    ))
    
    conn.commit()
    conn.close()
```

### Add Email Notifications

```python
def send_email_notification(self, result: Dict, failures: List[str]):
    """Send email when quality gate fails"""
    import smtplib
    from email.mime.text import MIMEText
    
    if not failures:
        return
    
    msg = MIMEText(f"""
    Evaluation Quality Gate Failed
    
    Failures:
    {chr(10).join(failures)}
    
    View full results: {result.get('output_path')}
    """)
    
    msg['Subject'] = '🚨 Evaluation Quality Gate Failed'
    msg['From'] = os.environ['EMAIL_FROM']
    msg['To'] = os.environ['EMAIL_TO']
    
    # Send email
    with smtplib.SMTP(os.environ['SMTP_SERVER']) as server:
        server.send_message(msg)
```

### Add Azure Monitor Integration

```python
from azure.monitor.opentelemetry import configure_azure_monitor
from opentelemetry import trace, metrics

def log_to_azure_monitor(self, result: Dict):
    """Log metrics to Azure Monitor"""
    configure_azure_monitor()
    
    tracer = trace.get_tracer(__name__)
    meter = metrics.get_meter(__name__)
    
    # Create metrics
    for metric_name, value in result['metrics'].items():
        counter = meter.create_counter(f"eval.{metric_name}")
        counter.add(value)
```

## Best Practices

✅ **Version control**: Track template modifications in your repo  
✅ **Environment variables**: Never hardcode credentials  
✅ **Error handling**: Template includes try/except - keep it  
✅ **Logging**: Add detailed logs for debugging  
✅ **Testing**: Test the pipeline with sample data before production use

## Common Customizations

### 1. Different Data Formats

If your data is in CSV or other formats:

```python
def load_data(self, data_path: str) -> List[Dict]:
    """Load data from CSV"""
    import pandas as pd
    
    df = pd.read_csv(data_path)
    return df.to_dict('records')
```

### 2. Multi-Model Evaluation

Evaluate multiple models in one run:

```python
def run_multi_model(self, models: List[str], data_path: str):
    """Evaluate multiple models"""
    results = {}
    
    for model in models:
        os.environ["AZURE_OPENAI_DEPLOYMENT"] = model
        result = self.run(data_path, f"results/{model}/")
        results[model] = result
    
    # Compare models
    self.compare_models(results)
```

### 3. Custom Report Formats

Generate PDF reports:

```python
def generate_pdf_report(self, result: Dict, output_path: Path):
    """Generate PDF report"""
    from reportlab.lib.pagesizes import letter
    from reportlab.pdfgen import canvas
    
    c = canvas.Canvas(str(output_path), pagesize=letter)
    c.drawString(100, 750, "Evaluation Report")
    # Add metrics, charts, etc.
    c.save()
```

## Troubleshooting

**Issue**: "Module not found" errors  
**Solution**: Install all dependencies: `pip install -r setup/requirements.txt`

**Issue**: "Authentication failed"  
**Solution**: Check your `.env` file has correct Azure credentials

**Issue**: "Quality gate always fails"  
**Solution**: Adjust thresholds in `self.thresholds` to match your data

## Next Steps

1. **Copy template**: `cp templates/evaluation_pipeline.py my_pipeline.py`
2. **Customize**: Modify thresholds, add evaluators, adjust reports
3. **Test**: Run with sample data
4. **Deploy**: Integrate into your workflow

---

**Need Examples?** Check the [tutorials](../tutorials/) for step-by-step guides.

**Need Help?** See the [troubleshooting guide](../docs/troubleshooting.md).
