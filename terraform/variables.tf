variable "region" {
  description = "AWS region"
  type        = string
  default     = "us-east-1"
}

variable "aws_profile" {
  description = "AWS CLI profile used to authenticate (from ~/.aws/credentials). Can also be set with TF_VAR_aws_profile"
  type        = string
  default     = "default"
}

variable "email_from" {
  description = "Alert sender (must be verified in SES)"
  type        = string
}

variable "email_from_name" {
  description = "Display name of the alert sender, shown in the inbox"
  type        = string
  default     = "Radar de Milhas"
}

variable "email_to" {
  description = "Alert recipient (must also be verified while SES is in sandbox)"
  type        = string
}

variable "schedule" {
  description = "When to run (EventBridge Scheduler cron, in schedule_timezone). Default: every 2 hours from 06:00 to 22:00"
  type        = string
  default     = "cron(0 6-22/2 * * ? *)"

  validation {
    condition     = can(regex("^(cron|rate)\\(.+\\)$", var.schedule))
    error_message = "schedule must be a cron(...) or rate(...) expression."
  }
}

variable "schedule_timezone" {
  description = "IANA time zone used by the schedule"
  type        = string
  default     = "America/Manaus"
}

variable "min_bonus" {
  description = "Minimum Livelo -> LATAM Pass transfer bonus (%) to alert. 0 = no filter"
  type        = number
  default     = 100
}

variable "club_member" {
  description = "Whether the user subscribes to Clube Livelo/LATAM Pass. When false, the e-mail reminds to check the non-member bonus"
  type        = bool
  default     = false
}

variable "log_retention_days" {
  description = "CloudWatch log retention in days"
  type        = number
  default     = 14
}

variable "page_price_class" {
  description = "CloudFront price class for the promotions page. PriceClass_All includes the São Paulo edge"
  type        = string
  default     = "PriceClass_All"
}
