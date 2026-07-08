output "log_bucket_arn" {
  description = "ARN of the S3 bucket storing CloudTrail and Config logs."
  value       = aws_s3_bucket.logs.arn
}

output "cloudtrail_arn" {
  description = "ARN of the organization CloudTrail."
  value       = aws_cloudtrail.org.arn
}

output "config_recorder_name" {
  description = "Name of the AWS Config configuration recorder."
  value       = aws_config_configuration_recorder.this.name
}

output "guardduty_detector_id" {
  description = "GuardDuty detector id, or null when GuardDuty is disabled."
  value       = try(aws_guardduty_detector.this[0].id, null)
}
