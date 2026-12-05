# 毎回オリジンまで届くようにキャッシュは無効にし、CloudFront-Viewer-*ヘッダーをオリジンへ渡す。
# ホノルルLocal ZoneのALBがプロビジョニング中のまま終わらなかったため、EC2のパブリックDNS名を直接オリジンにする。
# 独自ドメインと証明書を用意しない検証用の割り切りとして、CloudFrontからEC2へはHTTPで接続する。

resource "aws_cloudfront_distribution" "this" {
  enabled     = true
  comment     = var.name_prefix
  price_class = "PriceClass_100"
  aliases     = [var.domain_name]
  web_acl_id  = aws_wafv2_web_acl.this.arn

  origin {
    domain_name = aws_instance.app.public_dns
    origin_id   = "ec2"

    custom_origin_config {
      http_port              = 8080
      https_port             = 443
      origin_protocol_policy = "http-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
  }

  default_cache_behavior {
    target_origin_id         = "ec2"
    viewer_protocol_policy   = "redirect-to-https"
    allowed_methods          = ["GET", "HEAD"]
    cached_methods           = ["GET", "HEAD"]
    cache_policy_id          = data.aws_cloudfront_cache_policy.caching_disabled.id
    origin_request_policy_id = data.aws_cloudfront_origin_request_policy.all_viewer.id
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    acm_certificate_arn      = aws_acm_certificate_validation.this.certificate_arn
    ssl_support_method       = "sni-only"
    minimum_protocol_version = "TLSv1.2_2021"
  }
}
