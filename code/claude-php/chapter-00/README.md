# Chapter 00: Quick Start Guide

Welcome to the Claude for PHP Developers series! This chapter gets you up and running with Claude API in PHP.

## 🎯 What You'll Learn

- Making your first API call to Claude
- Text generation and analysis
- Code analysis with Claude
- Data extraction from unstructured text
- Tracking API costs and token usage

## 📋 Prerequisites

- PHP 8.2 or higher
- Composer installed
- Anthropic API key ([get one here](https://console.anthropic.com/))

## 🚀 Quick Start

### 1. Install Dependencies

```bash
composer install
```

### 2. Configure API Key

```bash
cp .env.example .env
```

Edit `.env` and add your Anthropic API key. You can also export `ANTHROPIC_API_KEY` in your shell and skip creating `.env`.

```
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

### 3. Run Examples

```bash
# Basic quickstart
php examples/quickstart.php

# Text generation
php examples/text-generation.php

# Code analysis
php examples/code-analysis.php

# Data extraction
php examples/data-extraction.php

# Cost tracking
php examples/cost-tracking.php
```

## 📁 Files Overview

### Examples

- **`quickstart.php`** - Your first Claude API call
- **`text-generation.php`** - Generate various types of content
- **`code-analysis.php`** - Analyze and explain code
- **`data-extraction.php`** - Extract structured data from text
- **`cost-tracking.php`** - Monitor API usage and costs

### Source Files

- **`src/ClaudeClient.php`** - Reusable Claude API client
- **`src/CostCalculator.php`** - Calculate API costs from token usage

## 💡 Key Concepts

### Making a Request

```php
use ClaudePhp\ClaudePhp;

$client = new ClaudePhp(
    apiKey: getenv('ANTHROPIC_API_KEY') ?: null
);

$response = $client->messages()->create([
    'model' => 'claude-sonnet-5-5',
    'max_tokens' => 4096,
    'output_config' => ['effort' => 'low'],
    'messages' => [
        ['role' => 'user', 'content' => 'Hello, Claude!']
    ]
]);

foreach ($response->content as $block) {
    if ($block['type'] === 'text') {
        echo $block['text'];
    }
}
```

Sonnet 5.5 can return thinking blocks before text and rejects `temperature`, `top_p`, and `top_k`. See the [Sonnet 5.5 migration guide](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide).

### Token Usage

Every API call returns token usage information:

```php
echo "Input tokens: " . $response->usage->input_tokens . "\n";
echo "Output tokens: " . $response->usage->output_tokens . "\n";
```

### Error Handling

Always wrap API calls in try-catch blocks:

```php
try {
    $response = $client->messages()->create([...]);
} catch (\ClaudePhp\Exceptions\APIError $e) {
    echo "API Error: " . $e->getMessage() . "\n";
}
```

## 🎓 Next Steps

After completing this chapter:

1. **Chapter 01** - Deep dive into Claude API and models
2. **Chapter 02** - Authentication and security best practices
3. **Chapter 03** - Making production-ready requests

## 📊 Cost Management

The `cost-tracking.php` example estimates standard input and output token costs for short prompts. See [Anthropic’s API pricing](https://platform.claude.com/docs/en/about-claude/pricing) for current rates.

## 🐛 Troubleshooting

### "API key not found"
- Set `ANTHROPIC_API_KEY` in the shell or put your key in the project’s `.env` file
- Check that the key starts with `sk-ant-`

### "Connection timeout"
- Check your internet connection
- Verify API status at [status.anthropic.com](https://status.anthropic.com)

### "Rate limit exceeded"
- You've hit your API rate limit
- Wait a moment and try again
- Consider implementing exponential backoff (covered in Chapter 10)

## 📚 Resources

- **[Official Anthropic Documentation](https://docs.anthropic.com/)** — Complete API reference
- **[Official PHP SDK on GitHub](https://github.com/anthropics/anthropic-sdk-php)** — Anthropic's official PHP implementation
- **[Claude-PHP-SDK](https://github.com/claude-php/Claude-PHP-SDK)** — Community resources and examples
- **[PHP SDK on Packagist](https://packagist.org/packages/claude-php/claude-php-sdk)** — Composer package
- **[Community Discord](https://discord.gg/anthropic)** — Get help and discuss

## 💬 Support

Questions? Issues? Open a [GitHub issue](https://github.com/dalehurley/codewithphp/issues) or join the discussion!
