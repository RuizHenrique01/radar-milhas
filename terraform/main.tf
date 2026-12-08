locals {
  name = "radar-milhas"
  src  = "${path.module}/../src"
}

# ---------------------------------------------------------------------------
# SES — e-mail identity verification (sandbox mode)
# ---------------------------------------------------------------------------
resource "aws_ses_email_identity" "sender" {
  email = var.email_from
}

resource "aws_ses_email_identity" "recipient" {
  count = var.email_to == var.email_from ? 0 : 1
  email = var.email_to
}

# ---------------------------------------------------------------------------
# DynamoDB — already alerted promotions (expire via TTL)
# ---------------------------------------------------------------------------
resource "aws_dynamodb_table" "seen_promotions" {
  name         = "${local.name}-seen-promotions"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "link"

  attribute {
    name = "link"
    type = "S"
  }

  ttl {
    attribute_name = "expires_at"
    enabled        = true
  }

  server_side_encryption {
    enabled = true
  }
}

# ---------------------------------------------------------------------------
# IAM — least privilege
# ---------------------------------------------------------------------------
data "aws_iam_policy_document" "lambda_assume_role" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "promotion_monitor" {
  name               = "${local.name}-promotion-monitor-role"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume_role.json
}

data "aws_iam_policy_document" "promotion_monitor" {
  statement {
    sid       = "Logs"
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.promotion_monitor.arn}:*"]
  }

  statement {
    sid       = "Dedup"
    actions   = ["dynamodb:PutItem"]
    resources = [aws_dynamodb_table.seen_promotions.arn]
  }

  statement {
    sid       = "PublishPage"
    actions   = ["s3:PutObject"]
    resources = ["${aws_s3_bucket.page.arn}/index.html"]
  }

  statement {
    sid       = "SendAlert"
    actions   = ["ses:SendEmail"]
    resources = ["*"]
    condition {
      test     = "StringEquals"
      variable = "ses:FromAddress"
      values   = [var.email_from]
    }
  }
}

resource "aws_iam_role_policy" "promotion_monitor" {
  role   = aws_iam_role.promotion_monitor.id
  policy = data.aws_iam_policy_document.promotion_monitor.json
}

# ---------------------------------------------------------------------------
# Lambda — packages the whole src/ folder
# ---------------------------------------------------------------------------
data "archive_file" "promotion_monitor" {
  type        = "zip"
  source_dir  = local.src
  excludes    = ["requirements.txt", "**/__pycache__/**"]
  output_path = "${path.module}/build/promotion_monitor.zip"
}

resource "aws_cloudwatch_log_group" "promotion_monitor" {
  name              = "/aws/lambda/${local.name}-promotion-monitor"
  retention_in_days = var.log_retention_days
}

resource "aws_lambda_function" "promotion_monitor" {
  function_name    = "${local.name}-promotion-monitor"
  role             = aws_iam_role.promotion_monitor.arn
  runtime          = "python3.12"
  handler          = "entrypoints.lambdas.promotion_monitor.handler.lambda_handler"
  filename         = data.archive_file.promotion_monitor.output_path
  source_code_hash = data.archive_file.promotion_monitor.output_base64sha256
  timeout          = 60
  memory_size      = 128

  environment {
    variables = {
      TABLE_NAME  = aws_dynamodb_table.seen_promotions.name
      EMAIL_FROM  = var.email_from
      EMAIL_TO    = var.email_to
      MIN_BONUS   = tostring(var.min_bonus)
      CLUB_MEMBER = tostring(var.club_member)
      PAGE_BUCKET = aws_s3_bucket.page.id
    }
  }

  depends_on = [aws_cloudwatch_log_group.promotion_monitor]
}

# ---------------------------------------------------------------------------
# EventBridge — schedule
# ---------------------------------------------------------------------------
resource "aws_cloudwatch_event_rule" "schedule" {
  name                = "${local.name}-schedule"
  schedule_expression = var.schedule
}

resource "aws_cloudwatch_event_target" "promotion_monitor" {
  rule = aws_cloudwatch_event_rule.schedule.name
  arn  = aws_lambda_function.promotion_monitor.arn
}

resource "aws_lambda_permission" "eventbridge" {
  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.promotion_monitor.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.schedule.arn
}
