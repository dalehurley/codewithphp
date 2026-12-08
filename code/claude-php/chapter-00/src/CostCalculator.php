<?php

declare(strict_types=1);

namespace ClaudePhp\QuickStart;

/**
 * CostCalculator - Calculate API costs from token usage
 *
 * This class helps you track and calculate the cost of using Claude API
 * using standard Claude API token rates for the chapter examples.
 */
class CostCalculator
{
    /**
     * Standard rates in USD per million tokens. Haiku 5.5 rates assume prompts of up to 100,000 tokens.
     * @see https://platform.claude.com/docs/en/about-claude/pricing
     */
    private const PRICING = [
        'claude-sonnet-5-5' => [
            'input' => 2.00,
            'output' => 10.00
        ],
        'claude-opus-5-5' => [
            'input' => 4.00,
            'output' => 20.00
        ],
        'claude-haiku-5-5' => [
            'input' => 0.10,
            'output' => 0.50
        ]
    ];

    private string $model;
    private int $totalInputTokens = 0;
    private int $totalOutputTokens = 0;

    /**
     * Create a new cost calculator
     *
     * @param string $model The Claude model being used
     */
    public function __construct(string $model = 'claude-sonnet-5-5')
    {
        $this->model = $model;
    }

    /**
     * Add token usage from an API response
     *
     * @param int $inputTokens Number of input tokens used
     * @param int $outputTokens Number of output tokens generated
     * @return void
     */
    public function addUsage(int $inputTokens, int $outputTokens): void
    {
        $this->totalInputTokens += $inputTokens;
        $this->totalOutputTokens += $outputTokens;
    }

    /**
     * Add token usage from an API response object
     *
     * @param object $response The API response containing usage information
     * @return void
     */
    public function addUsageFromResponse(object $response): void
    {
        $this->addUsage(
            $response->usage->input_tokens,
            $response->usage->output_tokens
        );
    }

    /**
     * Calculate cost for specific token usage
     *
     * @param int $inputTokens Number of input tokens
     * @param int $outputTokens Number of output tokens
     * @param string|null $model Model to calculate for (uses instance model if null)
     * @return float Cost in USD
     */
    public function calculateCost(
        int $inputTokens,
        int $outputTokens,
        ?string $model = null
    ): float {
        $model = $model ?? $this->model;

        if (!isset(self::PRICING[$model])) {
            throw new \InvalidArgumentException("Unknown model: {$model}");
        }

        $pricing = self::PRICING[$model];

        $inputCost = ($inputTokens / 1_000_000) * $pricing['input'];
        $outputCost = ($outputTokens / 1_000_000) * $pricing['output'];

        return $inputCost + $outputCost;
    }

    /**
     * Get total cost for all tracked usage
     *
     * @return float Total cost in USD
     */
    public function getTotalCost(): float
    {
        return $this->calculateCost($this->totalInputTokens, $this->totalOutputTokens);
    }

    /**
     * Get total input tokens tracked
     *
     * @return int Total input tokens
     */
    public function getTotalInputTokens(): int
    {
        return $this->totalInputTokens;
    }

    /**
     * Get total output tokens tracked
     *
     * @return int Total output tokens
     */
    public function getTotalOutputTokens(): int
    {
        return $this->totalOutputTokens;
    }

    /**
     * Get total tokens tracked (input + output)
     *
     * @return int Total tokens
     */
    public function getTotalTokens(): int
    {
        return $this->totalInputTokens + $this->totalOutputTokens;
    }

    /**
     * Reset all tracked usage
     *
     * @return void
     */
    public function reset(): void
    {
        $this->totalInputTokens = 0;
        $this->totalOutputTokens = 0;
    }

    /**
     * Get a formatted summary of usage and costs
     *
     * @return string Formatted summary
     */
    public function getSummary(): string
    {
        $cost = $this->getTotalCost();

        return sprintf(
            "Model: %s\n" .
            "Input Tokens: %s\n" .
            "Output Tokens: %s\n" .
            "Total Tokens: %s\n" .
            "Total Cost: $%.6f USD",
            $this->model,
            number_format($this->totalInputTokens),
            number_format($this->totalOutputTokens),
            number_format($this->getTotalTokens()),
            $cost
        );
    }

    /**
     * Get pricing information for a specific model
     *
     * @param string $model The model to get pricing for
     * @return array<string, float> Array with 'input' and 'output' prices per million tokens
     */
    public static function getPricing(string $model): array
    {
        if (!isset(self::PRICING[$model])) {
            throw new \InvalidArgumentException("Unknown model: {$model}");
        }

        return self::PRICING[$model];
    }

    /**
     * Get all available models with pricing
     *
     * @return array<string, array<string, float>> All models and their pricing
     */
    public static function getAllPricing(): array
    {
        return self::PRICING;
    }
}
