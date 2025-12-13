import yaml

# Read existing config
with open('config.yaml', 'r', encoding='utf-8') as f:
    config = yaml.safe_load(f)

# Add or update Gemini configuration
if 'gemini' not in config:
    config['gemini'] = {}

config['gemini']['api_key'] = 'AIzaSyB-nYIPZjp6aEg7BJI9JrAPAw5ehL2e-Bs'
config['gemini']['model'] = 'gemini-1.5-pro'
config['gemini']['enable_analysis'] = True
config['gemini']['analysis_interval'] = 30

# Write back to file
with open('config.yaml', 'w', encoding='utf-8') as f:
    yaml.dump(config, f, allow_unicode=True, default_flow_style=False)

print('✓ Gemini API配置已成功添加到config.yaml')
print('  - API Key: AIzaSyB-nYIPZjp6aEg7BJI9JrAPAw5ehL2e-Bs')
print('  - Model: gemini-1.5-pro')
print('  - 自动分析: 已启用')
print('  - 分析间隔: 30分钟')
