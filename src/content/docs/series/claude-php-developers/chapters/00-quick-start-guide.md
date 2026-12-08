---
seoTitle: "Claude API in PHP Quick Start"
title: "00: Quick Start Guide"
description: "Get Claude running in PHP in 5 minutes. Practical examples for text generation, code analysis, and data extraction with immediate results."
sidebar:
  label: "00: Quick Start Guide"
  order: 0
  badge:
    text: Beginner
    variant: success
---

![00: Quick Start Guide](/images/claude-php/chapter-00-hero-full.webp)

# Chapter 00: Quick Start Guide

**Got 5 minutes?** This guide gets you from zero to making your first Claude API call in PHP. You'll see practical examples of text generation, code analysis, and data extraction—the three most common use cases for Claude in PHP applications.

::: info
This is a reference guide, not a traditional tutorial. For step-by-step learning and deeper understanding, start with [Chapter 01: Introduction to Claude API](/series/claude-php-developers/chapters/01-introduction-to-claude-api).
:::

## Prerequisites

- **PHP 8.2+** for these quick-start examples (`php --version`)
- **Composer** installed (`composer --version`)
- **Anthropic API key** (we'll show you how to get one below)

**Estimated Time**: 5-10 minutes

## Quick Setup

### Get Your API Key

1. **Sign up** at [console.anthropic.com](https://console.anthropic.com)
2. **Add payment method** (required for API access)
3. **Generate API key** from Settings → API Keys
4. **Copy the key** (starts with `sk-ant-`)

::: warning
Keep your API key secret! Never commit it to version control.
:::

### Install the PHP SDK

Create a new project directory and install the Claude-PHP-SDK:

**Unix/Mac/Linux:**

```bash
# Create project directory
mkdir claude-quickstart && cd claude-quickstart

# Install Claude-PHP-SDK
composer require claude-php/claude-php-sdk
```

**Windows (PowerShell):**

```powershell
# Create project directory
New-Item -ItemType Directory -Path claude-quickstart
Set-Location claude-quickstart

# Install Claude-PHP-SDK
composer require claude-php/claude-php-sdk
```

### Your First Claude Request

Create a file called `quickstart.php` in the project folder:

```php
<?php
# filename: quickstart.php
declare(strict_types=1);

require __DIR__ . '/vendor/autoload.php';

use ClaudePhp\ClaudePhp;

$apiKey = getenv('ANTHROPIC_API_KEY');
if ($apiKey === false || $apiKey === '') {
    fwrite(STDERR, "Set ANTHROPIC_API_KEY before running this script.\n");
    exit(1);
}

$client = new ClaudePhp(apiKey: $apiKey);

// Make your first API call
$response = $client->messages()->create([
    'model' => 'claude-sonnet-5-5',
    'max_tokens' => 4096,
    'output_config' => ['effort' => 'low'],
    'messages' => [
        [
            'role' => 'user',
            'content' => 'Explain what PHP generators are in one paragraph.'
        ]
    ]
]);

// Output the response
foreach ($response->content as $block) {
    if ($block['type'] === 'text') {
        echo $block['text'];
    }
}
```

Run it with your API key:

**Unix/Mac/Linux:**

```bash
# Set your API key (replace with your actual key)
export ANTHROPIC_API_KEY="sk-ant-your-key-here"

# Run the script
php quickstart.php
```

**Windows (PowerShell):**

```powershell
# Set your API key (replace with your actual key)
$env:ANTHROPIC_API_KEY="sk-ant-your-key-here"

# Run the script
php quickstart.php
```

You should see a short explanation of PHP generators. The response can start with a thinking block, so the example prints each block whose type is `text`. The token limit covers thinking and the answer. See [Anthropic’s Sonnet 5.5 migration guide](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide).

### Verify Your Setup

Check the PHP and Composer versions and confirm the key is available to PHP.

```bash
php --version
composer --version
php -r 'exit(getenv("ANTHROPIC_API_KEY") ? 0 : 1);'
```

The key check exits with status 0 when the variable is set and 1 when it is missing or empty.

## 🚦 Which Use Case Do You Need?

```
Need Claude in PHP?
├─ Generate text content?
│  └─ → Use Case 1: Text Generation
├─ Analyze or review code?
│  └─ → Use Case 2: Code Analysis
├─ Extract structured data?
│  └─ → Use Case 3: Data Extraction
├─ Need specialized AI assistant?
│  └─ → Use System Prompts
├─ Need real-time responses?
│  └─ → Use Streaming
└─ Not sure? → Start with Use Case 1
```

## 🎯 "I Need To..."

Create an `examples` directory next to `quickstart.php` and save each example at the path in its first comment. Run the examples from the project folder.

### Generate Text Content

Need to generate product descriptions, summaries, or creative text? Here's the pattern:

**→ [Full Guide: Text Generation](/series/claude-php-developers/chapters/05-prompt-engineering-basics)**

```php
<?php
# filename: examples/01-text-generation.php
declare(strict_types=1);

require __DIR__ . '/../vendor/autoload.php';

use ClaudePhp\ClaudePhp;

$client = new ClaudePhp(apiKey: getenv('ANTHROPIC_API_KEY') ?: null);

function generateProductDescription(ClaudePhp $client, string $productName, array $features): string
{
    $featuresList = implode("\n", array_map(fn($f) => "- $f", $features));

    $response = $client->messages()->create([
        'model' => 'claude-sonnet-5-5',
        'max_tokens' => 4096,
        'output_config' => ['effort' => 'low'],
        'messages' => [[
            'role' => 'user',
            'content' => "Write a compelling product description for:\n\nProduct: {$productName}\n\nFeatures:\n{$featuresList}\n\nMake it engaging and benefit-focused."
        ]]
    ]);

    $text = '';
    foreach ($response->content as $block) {
        if ($block['type'] === 'text') {
            $text .= $block['text'];
        }
    }

    return $text;
}

// Example usage
$description = generateProductDescription(
    client: $client,
    productName: 'Laravel Cloud',
    features: [
        'One-click deployment',
        'Auto-scaling infrastructure',
        'Built-in monitoring',
        '99.99% uptime SLA'
    ]
);

echo "Generated Description:\n\n{$description}\n";
```

### Analyze Code

Need to review code for security issues, bugs, or improvements?

**→ [Related project: Documentation Generator](/series/claude-php-developers/chapters/27-documentation-generator/)**

````php
<?php
# filename: examples/02-code-analysis.php
declare(strict_types=1);

require __DIR__ . '/../vendor/autoload.php';

use ClaudePhp\ClaudePhp;

$client = new ClaudePhp(apiKey: getenv('ANTHROPIC_API_KEY') ?: null);

function analyzeCode(ClaudePhp $client, string $code): string
{
    $response = $client->messages()->create([
        'model' => 'claude-sonnet-5-5',
        'max_tokens' => 4096,
        'output_config' => ['effort' => 'low'],
        'messages' => [[
            'role' => 'user',
            'content' => "Analyze this PHP code for potential issues, security vulnerabilities, and suggest improvements:\n\n```php\n{$code}\n```"
        ]]
    ]);

    $text = '';
    foreach ($response->content as $block) {
        if ($block['type'] === 'text') {
            $text .= $block['text'];
        }
    }

    return $text;
}

// Example: Analyze a potentially problematic function
$codeToAnalyze = <<<'PHP'
function getUserData($userId) {
    $db = new PDO('mysql:host=localhost;dbname=app', 'root', '');
    $result = $db->query("SELECT * FROM users WHERE id = " . $userId);
    return $result->fetch();
}
PHP;

echo "Code Analysis:\n\n";
echo analyzeCode($client, $codeToAnalyze);
````

### Extract Structured Data

Need to extract contact info, product details, or other structured data from text?

**→ [Full Guide: Data Extraction](/series/claude-php-developers/chapters/30-data-extraction/)**

````php
<?php
# filename: examples/03-data-extraction.php
declare(strict_types=1);

require __DIR__ . '/../vendor/autoload.php';

use ClaudePhp\ClaudePhp;

$client = new ClaudePhp(apiKey: getenv('ANTHROPIC_API_KEY') ?: null);

function extractContactInfo(ClaudePhp $client, string $text): array
{
    $response = $client->messages()->create([
        'model' => 'claude-sonnet-5-5',
        'max_tokens' => 4096,
        'output_config' => ['effort' => 'low'],
        'messages' => [[
            'role' => 'user',
            'content' => "Extract contact information from this text and return as JSON with fields: name, email, phone, company. If a field is not found, use null.\n\nText: {$text}\n\nReturn only valid JSON, no explanation."
        ]]
    ]);

    $jsonText = '';
    foreach ($response->content as $block) {
        if ($block['type'] === 'text') {
            $jsonText .= $block['text'];
        }
    }

    // Extract JSON from response (may be wrapped in markdown code blocks)
    if (preg_match('/```json\s*(\{.*?\})\s*```/s', $jsonText, $matches)) {
        $jsonText = $matches[1];
    } elseif (preg_match('/(\{.*?\})/s', $jsonText, $matches)) {
        $jsonText = $matches[1];
    }

    return json_decode($jsonText, true) ?? [];
}

// Example: Extract from business card text
$businessCard = <<<TEXT
John Smith
Senior PHP Developer
Acme Corporation
Email: john.smith@acme.com
Mobile: +1 (555) 123-4567
TEXT;

$contact = extractContactInfo($client, $businessCard);

echo "Extracted Contact Information:\n";
print_r($contact);
````

### Use System Prompts

Define Claude's role and expertise for specialized responses:

**→ [Full Guide: System Prompts](/series/claude-php-developers/chapters/07-system-prompts-roles)**

```php
<?php
# filename: examples/04-system-prompt.php
declare(strict_types=1);

require __DIR__ . '/../vendor/autoload.php';

use ClaudePhp\ClaudePhp;

$client = new ClaudePhp(apiKey: getenv('ANTHROPIC_API_KEY') ?: null);

// System prompt defines Claude's role and expertise
$response = $client->messages()->create([
    'model' => 'claude-sonnet-5-5',
    'max_tokens' => 4096,
    'output_config' => ['effort' => 'low'],
    'system' => 'You are a senior PHP code reviewer. Analyze code for type safety, security issues, and best practices. Always suggest improvements using PHP 8.6+ features.',
    'messages' => [[
        'role' => 'user',
        'content' => 'Review this function: function getUser($id) { return $db->query("SELECT * FROM users WHERE id = " . $id); }'
    ]]
]);

foreach ($response->content as $block) {
    if ($block['type'] === 'text') {
        echo $block['text'];
    }
}
```

### Stream Responses

Get real-time responses for better UX:

**→ [Full Guide: Streaming](/series/claude-php-developers/chapters/06-streaming-responses)**

```php
<?php
# filename: examples/05-streaming.php
declare(strict_types=1);

require __DIR__ . '/../vendor/autoload.php';

use ClaudePhp\ClaudePhp;

$client = new ClaudePhp(apiKey: getenv('ANTHROPIC_API_KEY') ?: null);

// Stream responses for real-time output
$stream = $client->messages()->stream([
    'model' => 'claude-sonnet-5-5',
    'max_tokens' => 4096,
    'output_config' => ['effort' => 'low'],
    'messages' => [[
        'role' => 'user',
        'content' => 'Explain PHP generators in detail.'
    ]]
]);

foreach ($stream as $event) {
    if ($event['type'] === 'content_block_delta' && $event['delta']['type'] === 'text_delta') {
        echo $event['delta']['text'];
        flush(); // Send output immediately
    }
}
```

## Quick Reference: Response Structure

Every Claude API response follows this structure:

```php
$response = $client->messages()->create([...]);

// Read text blocks in order. Other blocks may appear first.
foreach ($response->content as $block) {
    if ($block['type'] === 'text') {
        echo $block['text'];
    }
}

// Check usage (for cost tracking)
$inputTokens = $response->usage->input_tokens;
$outputTokens = $response->usage->output_tokens;

// Get the model used
$model = $response->model;

// Response metadata
$id = $response->id;
$role = $response->role; // Always 'assistant'
$stopReason = $response->stop_reason; // 'end_turn', 'max_tokens', etc.
```

## 🚦 Model Selection Guide

Choose the right model for your use case:

| Claude API model ID | Best for |
| --- | --- |
| `claude-haiku-5-5` | High-volume tasks such as classification and routing |
| `claude-sonnet-5-5` | General-purpose work that needs a balance of speed and capability |
| `claude-opus-5-5` | More demanding coding and reasoning tasks |

See [Anthropic’s model overview](https://platform.claude.com/docs/en/models/overview) for current features and model IDs.

**→ [Related guide: Token Management](/series/claude-php-developers/chapters/09-token-management/)**

## 💡 Quick Wins

### Error Handling

Always handle errors in production:

```php
<?php
# filename: examples/06-error-handling.php
declare(strict_types=1);

require __DIR__ . '/../vendor/autoload.php';

use ClaudePhp\ClaudePhp;
use ClaudePhp\Exceptions\APIError;
use ClaudePhp\Exceptions\RateLimitError;

$client = new ClaudePhp(apiKey: getenv('ANTHROPIC_API_KEY') ?: null);

try {
    $response = $client->messages()->create([
        'model' => 'claude-sonnet-5-5',
        'max_tokens' => 4096,
        'output_config' => ['effort' => 'low'],
        'messages' => [[
            'role' => 'user',
            'content' => 'Hello, Claude!'
        ]]
    ]);

    foreach ($response->content as $block) {
        if ($block['type'] === 'text') {
            echo $block['text'];
        }
    }

} catch (RateLimitError $e) {
    // Handle rate limiting
    echo "Rate limit exceeded. Please try again later.\n";
    error_log("Rate limit: " . $e->getMessage());

} catch (APIError $e) {
    // Handle API errors
    echo "API error occurred: " . $e->getMessage() . "\n";
    error_log("Claude API error: " . $e->getMessage());

} catch (\Exception $e) {
    // Handle unexpected errors
    echo "Unexpected error: " . $e->getMessage() . "\n";
    error_log("Unexpected error: " . $e->getMessage());
}
```

**→ [Full Guide: Error Handling](/series/claude-php-developers/chapters/10-error-handling-rate-limiting/)**

### Cost Tracking

Monitor your API usage and costs:

```php
<?php
# filename: examples/07-cost-tracking.php
declare(strict_types=1);

require __DIR__ . '/../vendor/autoload.php';

use ClaudePhp\ClaudePhp;

$client = new ClaudePhp(apiKey: getenv('ANTHROPIC_API_KEY') ?: null);

$response = $client->messages()->create([
    'model' => 'claude-sonnet-5-5',
    'max_tokens' => 4096,
    'output_config' => ['effort' => 'low'],
    'messages' => [[
        'role' => 'user',
        'content' => 'Explain dependency injection in PHP.'
    ]]
]);

// Calculate cost
$inputTokens = $response->usage->input_tokens;
$outputTokens = $response->usage->output_tokens;

// Standard Sonnet 5.5 pricing in USD per million tokens
$inputCostPer1M = 2.00;
$outputCostPer1M = 10.00;

$inputCost = ($inputTokens / 1_000_000) * $inputCostPer1M;
$outputCost = ($outputTokens / 1_000_000) * $outputCostPer1M;
$totalCost = $inputCost + $outputCost;

echo "Response:\n";
foreach ($response->content as $block) {
    if ($block['type'] === 'text') {
        echo $block['text'];
    }
}
echo "\n\n";
echo "--- Usage Stats ---\n";
echo "Input tokens: {$inputTokens}\n";
echo "Output tokens: {$outputTokens}\n";
echo "Estimated cost: $" . number_format($totalCost, 6) . "\n";
```

See [Anthropic’s API pricing](https://platform.claude.com/docs/en/about-claude/pricing) for current rates.

**→ [Full Guide: Cost Management](/series/claude-php-developers/chapters/39-cost-optimization/)**

### Environment Configuration

For production applications, use environment variables:

```bash
# .env file
ANTHROPIC_API_KEY=sk-ant-your-key-here
ANTHROPIC_MODEL=claude-sonnet-5-5
ANTHROPIC_MAX_TOKENS=4096
```

Save the file in the project root, add `.env` to `.gitignore`, and install vlucas/phpdotenv:

```bash
composer require vlucas/phpdotenv
```

```php
<?php
# filename: examples/08-environment-config.php
declare(strict_types=1);

require __DIR__ . '/../vendor/autoload.php';

use ClaudePhp\ClaudePhp;
use Dotenv\Dotenv;

// Load environment variables
$dotenv = Dotenv::createImmutable(__DIR__ . '/..');
$dotenv->safeLoad();
$apiKey = getenv('ANTHROPIC_API_KEY') ?: ($_ENV['ANTHROPIC_API_KEY'] ?? '');
$client = new ClaudePhp(apiKey: $apiKey);

// Use environment-based configuration
$response = $client->messages()->create([
    'model' => getenv('ANTHROPIC_MODEL') ?: ($_ENV['ANTHROPIC_MODEL'] ?? 'claude-sonnet-5-5'),
    'max_tokens' => (int) (getenv('ANTHROPIC_MAX_TOKENS') ?: ($_ENV['ANTHROPIC_MAX_TOKENS'] ?? 4096)),
    'messages' => [[
        'role' => 'user',
        'content' => 'What is Laravel Octane?'
    ]]
]);

foreach ($response->content as $block) {
    if ($block['type'] === 'text') {
        echo $block['text'];
    }
}
```

**→ [Related guide: Security Best Practices](/series/claude-php-developers/chapters/36-security-best-practices/)**

## 📖 Quick Reference: Common Parameters

Sonnet 5.5 rejects the sampling parameters `temperature`, `top_p`, and `top_k`. Omit them and use `output_config.effort` to control reasoning effort. See [Anthropic’s Sonnet 5.5 migration guide](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide).

```php
$response = $client->messages()->create([
    // Required
    'model' => 'claude-sonnet-5-5',
    'max_tokens' => 4096,
    'messages' => [
        ['role' => 'user', 'content' => 'Your prompt here']
    ],

    // Optional
    'output_config' => ['effort' => 'low'],
    'system' => 'You are a helpful PHP expert.',
    'stop_sequences' => ['END'],
]);
```

## 📖 Learning Paths

Some later chapters use older model IDs and request options. Consult [Anthropic’s Sonnet 5.5 migration guide](https://platform.claude.com/docs/en/models/sonnet-5-5/migration-guide) before running those examples against the direct API.

**If you have 30 minutes:**

1. Read this guide
2. [Chapter 01: Introduction to Claude API](/series/claude-php-developers/chapters/01-introduction-to-claude-api) — Understand models and capabilities
3. [Chapter 05: Prompt Engineering Basics](/series/claude-php-developers/chapters/05-prompt-engineering-basics) — Write effective prompts

**For deep learning:**

- Start with [Chapter 01: Introduction to Claude API](/series/claude-php-developers/chapters/01-introduction-to-claude-api) for comprehensive understanding
- [Chapter 03: Your First Claude Request](/series/claude-php-developers/chapters/03-first-claude-request) — Deep dive into request/response structure
- [Chapter 11: Tool Use Fundamentals](/series/claude-php-developers/chapters/11-tool-use-fundamentals) — Extend Claude with function calling

## ❓ FAQs

**Q: API key not working?**

- Ensure you've added a payment method to your Anthropic account
- Check the key starts with `sk-ant-`
- Verify the environment variable is set correctly

**Q: The API returns a 404 for the model?**

- Check that you are using `claude-sonnet-5-5` with the direct Claude API. Anthropic’s [model deprecations page](https://platform.claude.com/docs/en/about-claude/model-deprecations) lists retired IDs and their replacements.

**Q: Rate limit errors?**

- You've exceeded your API rate limit
- Implement exponential backoff retry logic → [Chapter 10: Error Handling](/series/claude-php-developers/chapters/10-error-handling-rate-limiting/)
- Consider upgrading your API tier

**Q: Empty or unexpected responses?**

- Check your `max_tokens` value (might be too low)
- Review your prompt for clarity and specificity → [Chapter 05: Prompt Engineering](/series/claude-php-developers/chapters/05-prompt-engineering-basics)
- Try a different model (Sonnet vs Haiku)

**Q: JSON parsing fails?**

- Claude may wrap JSON in markdown code blocks
- Use regex to extract JSON from response (see data extraction example above)
- Add "Return only valid JSON, no explanation" to your prompt

## Key Takeaways

- ✓ The examples use the community Claude PHP SDK
- ✓ Basic usage requires: model, max_tokens, and messages array
- ✓ Responses contain text content and usage statistics
- ✓ Always implement error handling for production
- ✓ Track token usage to monitor costs
- ✓ Choose the right model for your use case (Sonnet for most tasks)


---

<div class="series-cta">
  <h2>Ready for More?</h2>
  <p>Continue with the full series for comprehensive understanding.</p>
  <a href="/series/claude-php-developers/chapters/01-introduction-to-claude-api" class="cta-button">Start Course →</a>
</div>

## Further Reading

- **[Claude-PHP-SDK GitHub Repository](https://github.com/claude-php/Claude-PHP-SDK)** — Complete documentation and examples for the Claude-PHP-SDK
- **[Claude-PHP-SDK on Packagist](https://packagist.org/packages/claude-php/claude-php-sdk)** — Install via Composer
- **[Anthropic API Documentation](https://docs.anthropic.com)** — Complete Claude API reference and guides
- **[Official Anthropic PHP SDK](https://github.com/anthropics/anthropic-sdk-php)** — Alternative official SDK from Anthropic

## 💻 Code Samples

Download the companion project for runnable examples of the first request, text generation, code analysis, data extraction, and cost tracking.

**[View Chapter 00 Code Samples](https://github.com/dalehurley/codewithphp/tree/main/code/claude-php/chapter-00)**

Clone and run locally:

```bash
git clone https://github.com/dalehurley/codewithphp.git
cd codewithphp/code/claude-php/chapter-00
composer install
export ANTHROPIC_API_KEY="sk-ant-your-key-here"
php examples/quickstart.php
```
