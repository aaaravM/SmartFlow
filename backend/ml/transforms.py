# backend/ml/transforms.py

import json
import csv
from io import StringIO

class SmartFormatter:
    def __init__(self):
        self.transform_map = {
            ('table', 'email'): self.table_to_html,
            ('table', 'document'): self.table_to_html,
            ('table', 'chat'): self.table_to_markdown,
            ('table', 'ide'): self.table_to_csv,
            ('code', 'email'): self.code_to_html_block,
            ('code', 'document'): self.code_to_formatted,
            ('code', 'chat'): self.code_to_markdown_block,
            ('code', 'ide'): self.code_passthrough,
            ('json', 'email'): self.json_to_formatted,
            ('json', 'document'): self.json_to_formatted,
            ('json', 'chat'): self.json_to_code_block,
            ('json', 'ide'): self.json_to_formatted,
            ('url', 'email'): self.url_to_hyperlink,
            ('url', 'document'): self.url_to_hyperlink,
            ('url', 'chat'): self.url_passthrough,
            ('url', 'browser'): self.url_passthrough,
            ('plain_text', 'email'): self.text_passthrough,
            ('plain_text', 'document'): self.text_passthrough,
            ('plain_text', 'chat'): self.text_passthrough,
            ('citation', 'email'): self.citation_to_formatted,
            ('citation', 'document'): self.citation_to_formatted,
        }
    
    def transform(self, content, content_type, target_app):
        key = (content_type, target_app)
        transform_func = self.transform_map.get(key)
        
        if transform_func:
            return transform_func(content)
        else:
            return content
    
    def get_transform_name(self, content_type, target_app):
        transforms = {
            ('table', 'email'): 'HTML Table',
            ('table', 'document'): 'Formatted Table',
            ('table', 'chat'): 'Markdown Table',
            ('code', 'email'): 'HTML Code Block',
            ('code', 'chat'): 'Markdown Code Block',
            ('code', 'document'): 'Formatted Code',
            ('json', 'email'): 'Pretty JSON',
            ('json', 'ide'): 'Formatted JSON',
            ('url', 'email'): 'Hyperlink',
        }
        return transforms.get((content_type, target_app), 'Auto Format')
    
    # Table transforms
    def table_to_html(self, content):
        try:
            reader = csv.reader(StringIO(content))
            rows = list(reader)
            
            if not rows:
                return content
            
            html = '<table border="1" cellpadding="5" cellspacing="0">\n'
            html += '  <thead>\n    <tr>\n'
            for cell in rows[0]:
                html += f'      <th>{cell.strip()}</th>\n'
            html += '    </tr>\n  </thead>\n'
            html += '  <tbody>\n'
            for row in rows[1:]:
                html += '    <tr>\n'
                for cell in row:
                    html += f'      <td>{cell.strip()}</td>\n'
                html += '    </tr>\n'
            html += '  </tbody>\n'
            html += '</table>'
            
            return html
        except:
            return content
    
    def table_to_markdown(self, content):
        try:
            reader = csv.reader(StringIO(content))
            rows = list(reader)
            
            if not rows:
                return content
            
            md = '| ' + ' | '.join(rows[0]) + ' |\n'
            md += '| ' + ' | '.join(['---'] * len(rows[0])) + ' |\n'
            
            for row in rows[1:]:
                md += '| ' + ' | '.join(row) + ' |\n'
            
            return md
        except:
            return content
    
    def table_to_csv(self, content):
        return content
    
    # Code transforms
    def code_to_html_block(self, content):
        return f'<pre><code>{content}</code></pre>'
    
    def code_to_formatted(self, content):
        return f'```\n{content}\n```'
    
    def code_to_markdown_block(self, content):
        return f'```\n{content}\n```'
    
    def code_passthrough(self, content):
        return content
    
    # JSON transforms
    def json_to_formatted(self, content):
        try:
            obj = json.loads(content)
            return json.dumps(obj, indent=2)
        except:
            return content
    
    def json_to_code_block(self, content):
        try:
            obj = json.loads(content)
            formatted = json.dumps(obj, indent=2)
            return f'```json\n{formatted}\n```'
        except:
            return content
    
    # URL transforms
    def url_to_hyperlink(self, content):
        content = content.strip()
        return f'<a href="{content}">{content}</a>'
    
    def url_passthrough(self, content):
        return content
    
    # Text transforms
    def text_passthrough(self, content):
        return content
    
    # Citation transforms
    def citation_to_formatted(self, content):
        return content.strip()