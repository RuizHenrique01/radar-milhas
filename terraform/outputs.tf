output "lambda_name" {
  description = "Lambda function name (for aws lambda invoke)"
  value       = aws_lambda_function.promotion_monitor.function_name
}

output "dynamodb_table" {
  value = aws_dynamodb_table.seen_promotions.name
}

output "schedule" {
  value = aws_cloudwatch_event_rule.schedule.schedule_expression
}

output "page_url" {
  description = "Promotions page (updated on every run)"
  value       = "https://${aws_cloudfront_distribution.page.domain_name}"
}

output "page_bucket" {
  value = aws_s3_bucket.page.id
}
