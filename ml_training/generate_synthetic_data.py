import json
import random
from pathlib import Path

def generate_table_data(n=2000):
    """Generate CSV/table examples"""
    examples = []
    
    headers = [
        ["Name", "Email", "Phone", "Age"],
        ["Product", "Price", "Quantity", "Total"],
        ["Date", "Revenue", "Expenses", "Profit"],
        ["Employee", "Department", "Salary", "Years"],
        ["City", "Population", "Area", "Density"],
        ["Course", "Credits", "Professor", "Room"]
    ]
    
    for _ in range(n):
        header = random.choice(headers)
        rows = random.randint(3, 10)
        
        # Comma-separated
        if random.random() < 0.5:
            text = ",".join(header) + "\n"
            for _ in range(rows):
                row = [f"Data{random.randint(1,1000)}" for _ in header]
                text += ",".join(row) + "\n"
        # Tab-separated
        else:
            text = "\t".join(header) + "\n"
            for _ in range(rows):
                row = [f"Data{random.randint(1,1000)}" for _ in header]
                text += "\t".join(row) + "\n"
        
        examples.append(text.strip())
    
    return examples

def generate_code_data(n=2000):
    """Generate code examples"""
    examples = []
    
    python_templates = [
        "def {func}(x, y):\n    return x + y\n\nresult = {func}(5, 3)",
        "import numpy as np\nimport pandas as pd\n\ndata = pd.read_csv('file.csv')\nprint(data.head())",
        "class {name}:\n    def __init__(self, value):\n        self.value = value\n    \n    def get_value(self):\n        return self.value",
        "for i in range(10):\n    if i % 2 == 0:\n        print(f'Even: {{i}}')\n    else:\n        print(f'Odd: {{i}}')"
    ]
    
    js_templates = [
        "function {func}(a, b) {{\n    return a + b;\n}}\n\nconst result = {func}(5, 3);",
        "const data = await fetch('/api/data');\nconst json = await data.json();\nconsole.log(json);",
        "class {name} {{\n    constructor(value) {{\n        this.value = value;\n    }}\n    getValue() {{\n        return this.value;\n    }}\n}}",
        "const arr = [1, 2, 3, 4, 5];\nconst doubled = arr.map(x => x * 2);\nconsole.log(doubled);"
    ]
    
    for _ in range(n):
        if random.random() < 0.5:
            template = random.choice(python_templates)
            code = template.format(
                func=random.choice(['calculate', 'process', 'compute', 'analyze']),
                name=random.choice(['DataProcessor', 'Calculator', 'Handler', 'Manager'])
            )
        else:
            template = random.choice(js_templates)
            code = template.format(
                func=random.choice(['calculate', 'process', 'compute', 'analyze']),
                name=random.choice(['DataProcessor', 'Calculator', 'Handler', 'Manager'])
            )
        
        examples.append(code)
    
    return examples

def generate_json_data(n=2000):
    """Generate JSON examples"""
    examples = []
    
    templates = [
        {{"id": {id}, "name": "{name}", "email": "{email}", "active": {active}}},
        {{"user": "{user}", "age": {age}, "city": "{city}", "country": "{country}"}},
        {{"product": "{product}", "price": {price}, "stock": {stock}, "category": "{category}"}},
        {{"task": "{task}", "status": "{status}", "priority": {priority}, "assignee": "{assignee}"}}
    ]
    
    for _ in range(n):
        template = random.choice(templates)
        obj = str(template).format(
            id=random.randint(1, 1000),
            name=random.choice(['Alice', 'Bob', 'Charlie', 'David']),
            email=f"user{random.randint(1,999)}@example.com",
            active=random.choice(['true', 'false']),
            user=random.choice(['john_doe', 'jane_smith', 'alex_kim']),
            age=random.randint(18, 65),
            city=random.choice(['New York', 'London', 'Tokyo', 'Paris']),
            country=random.choice(['USA', 'UK', 'Japan', 'France']),
            product=random.choice(['Laptop', 'Phone', 'Tablet', 'Monitor']),
            price=round(random.uniform(100, 2000), 2),
            stock=random.randint(0, 100),
            category=random.choice(['Electronics', 'Furniture', 'Clothing']),
            task=random.choice(['Review PR', 'Fix bug', 'Update docs']),
            status=random.choice(['pending', 'in_progress', 'done']),
            priority=random.randint(1, 5),
            assignee=random.choice(['Alice', 'Bob', 'Charlie'])
        )
        examples.append(obj)
    
    return examples

def generate_url_data(n=1000):
    """Generate URL examples"""
    examples = []
    
    domains = ['example.com', 'github.com', 'stackoverflow.com', 'medium.com']
    protocols = ['http://', 'https://']
    paths = ['/docs/api', '/blog/post-123', '/user/profile', '/search?q=test']
    
    for _ in range(n):
        url = random.choice(protocols) + random.choice(domains) + random.choice(paths)
        examples.append(url)
    
    return examples

def generate_plain_text_data(n=1500):
    """Generate plain text examples"""
    examples = []
    
    sentences = [
        "The quick brown fox jumps over the lazy dog.",
        "Artificial intelligence is transforming the way we work.",
        "Machine learning models can process vast amounts of data.",
        "Software development requires continuous learning and adaptation.",
        "Data science combines statistics, programming, and domain knowledge."
    ]
    
    for _ in range(n):
        num_sentences = random.randint(2, 5)
        text = " ".join(random.choices(sentences, k=num_sentences))
        examples.append(text)
    
    return examples

def generate_citation_data(n=500):
    """Generate citation examples"""
    examples = []
    
    templates = [
        "{author} ({year}). {title}. {journal}, {volume}({issue}), {pages}.",
        "{author} et al. ({year}). {title}. In {conference} (pp. {pages}).",
        "{author} ({year}). {title}. {publisher}."
    ]
    
    for _ in range(n):
        template = random.choice(templates)
        citation = template.format(
            author=random.choice(['Smith, J.', 'Johnson, A.', 'Williams, R.']),
            year=random.randint(2015, 2024),
            title=random.choice(['Deep Learning', 'Neural Networks', 'AI Systems']),
            journal=random.choice(['Nature', 'Science', 'PNAS']),
            volume=random.randint(1, 50),
            issue=random.randint(1, 12),
            pages=f"{random.randint(100, 999)}-{random.randint(1000, 1500)}",
            conference=random.choice(['NeurIPS', 'ICML', 'CVPR']),
            publisher=random.choice(['MIT Press', 'Springer', 'Elsevier'])
        )
        examples.append(citation)
    
    return examples

def generate_context_data(n=5000):
    """Generate window title examples for context detection"""
    examples = []
    labels = []
    
    # Email clients
    email_patterns = [
        "Gmail - {subject}",
        "Outlook - Inbox",
        "Mail - {sender}",
        "Compose New Email - {client}"
    ]
    
    for _ in range(n // 5):
        pattern = random.choice(email_patterns)
        title = pattern.format(
            subject=random.choice(['Meeting Notes', 'Project Update', 'Weekly Report']),
            sender=random.choice(['john@example.com', 'alice@company.com']),
            client=random.choice(['Thunderbird', 'Apple Mail'])
        )
        examples.append(title)
        labels.append('email')
    
    # Document editors
    doc_patterns = [
        "{filename} - Microsoft Word",
        "{filename} - Google Docs",
        "{filename}.docx - LibreOffice Writer",
        "Document{num} - Pages"
    ]
    
    for _ in range(n // 5):
        pattern = random.choice(doc_patterns)
        title = pattern.format(
            filename=random.choice(['Report', 'Proposal', 'Notes', 'Draft']),
            num=random.randint(1, 99)
        )
        examples.append(title)
        labels.append('document')
    
    # Chat apps
    chat_patterns = [
        "Slack - #{channel}",
        "Discord - {server}",
        "Microsoft Teams - {team}",
        "WhatsApp - {contact}"
    ]
    
    for _ in range(n // 5):
        pattern = random.choice(chat_patterns)
        title = pattern.format(
            channel=random.choice(['general', 'engineering', 'random']),
            server=random.choice(['Tech Community', 'Developers']),
            team=random.choice(['Engineering', 'Marketing']),
            contact=random.choice(['John Doe', 'Team Group'])
        )
        examples.append(title)
        labels.append('chat')
    
    # IDEs
    ide_patterns = [
        "{filename} - Visual Studio Code",
        "{filename} - PyCharm",
        "{filename} - IntelliJ IDEA",
        "{project} - Sublime Text"
    ]
    
    for _ in range(n // 5):
        pattern = random.choice(ide_patterns)
        title = pattern.format(
            filename=random.choice(['main.py', 'app.js', 'index.html', 'utils.cpp']),
            project=random.choice(['my-app', 'project-x', 'website'])
        )
        examples.append(title)
        labels.append('ide')
    
    # Browsers
    browser_patterns = [
        "{title} - Google Chrome",
        "{title} - Mozilla Firefox",
        "{title} - Safari",
        "{query} - Search - Microsoft Edge"
    ]
    
    for _ in range(n // 5):
        pattern = random.choice(browser_patterns)
        title = pattern.format(
            title=random.choice(['Documentation', 'Stack Overflow', 'GitHub']),
            query=random.choice(['python tutorial', 'javascript async', 'ml models'])
        )
        examples.append(title)
        labels.append('browser')
    
    return examples, labels

def main():
    print("="*60)
    print("🔧 GENERATING SYNTHETIC TRAINING DATA")
    print("="*60 + "\n")
    
    # Generate content data
    print("Generating table data...")
    table_data = generate_table_data(2000)
    
    print("Generating code data...")
    code_data = generate_code_data(2000)
    
    print("Generating JSON data...")
    json_data = generate_json_data(2000)
    
    print("Generating URL data...")
    url_data = generate_url_data(1000)
    
    print("Generating plain text data...")
    text_data = generate_plain_text_data(1500)
    
    print("Generating citation data...")
    citation_data = generate_citation_data(500)
    
    # Combine content data
    all_texts = []
    all_labels = []
    label_classes = ['table', 'code', 'json', 'url', 'plain_text', 'citation']
    
    for i, data_list in enumerate([table_data, code_data, json_data, url_data, text_data, citation_data]):
        all_texts.extend(data_list)
        all_labels.extend([i] * len(data_list))
    
    # Shuffle
    combined = list(zip(all_texts, all_labels))
    random.shuffle(combined)
    all_texts, all_labels = zip(*combined)
    
    # Save content data
    data_dir = Path('data')
    data_dir.mkdir(exist_ok=True)
    
    content_data = {
        'texts': list(all_texts),
        'labels': list(all_labels),
        'label_classes': label_classes
    }
    
    with open(data_dir / 'synthetic_content_data.json', 'w') as f:
        json.dump(content_data, f)
    
    print(f"✅ Saved {len(all_texts)} content examples")
    
    # Generate context data
    print("\nGenerating context data...")
    context_texts, context_labels = generate_context_data(5000)
    
    context_label_classes = ['email', 'document', 'chat', 'ide', 'browser']
    context_label_indices = [context_label_classes.index(label) for label in context_labels]
    
    context_data = {
        'texts': context_texts,
        'labels': context_label_indices,
        'label_classes': context_label_classes
    }
    
    with open(data_dir / 'synthetic_context_data.json', 'w') as f:
        json.dump(context_data, f)
    
    print(f"✅ Saved {len(context_texts)} context examples")
    
    print("\n" + "="*60)
    print("✅ DATA GENERATION COMPLETE!")
    print("="*60)
    print(f"\nContent classes: {label_classes}")
    print(f"Context classes: {context_label_classes}")

if __name__ == '__main__':
    main()