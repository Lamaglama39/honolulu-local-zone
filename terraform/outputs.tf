output "url" {
  description = "カスタムドメインのURL"
  value       = "https://${var.domain_name}"
}

output "cloudfront_url" {
  description = "CloudFrontのデフォルトドメインのURL"
  value       = "https://${aws_cloudfront_distribution.this.domain_name}"
}

output "app_url" {
  description = "EC2に直接アクセスするURL(direct_access_cidrsに含まれる接続元からのみ到達できる)"
  value       = "http://${aws_instance.app.public_dns}:8080"
}

output "app_instance_id" {
  description = "アプリのEC2のインスタンスID(SSMセッションマネージャーで接続するとき用)"
  value       = aws_instance.app.id
}
