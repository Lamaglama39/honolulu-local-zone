variable "name_prefix" {
  description = "作成するリソース名に付与するプレフィックス"
  type        = string
  default     = "aloha-hnl"
}

variable "vpc_cidr" {
  description = "検証用VPCのCIDR。/24単位でパブリックサブネットを1つ切り出す。"
  type        = string
  default     = "10.40.0.0/16"
}

variable "instance_type" {
  description = "アプリのEC2のインスタンスタイプ。ホノルルLocal ZoneのT3はt3.mediumとt3.xlargeのみで、t3.mediumが最安。"
  type        = string
  default     = "t3.medium"
}

variable "hosted_zone_name" {
  description = "カスタムドメインのレコードを作るRoute 53のパブリックホストゾーン名"
  type        = string
}

variable "domain_name" {
  description = "CloudFrontに設定するカスタムドメイン(hosted_zone_nameのサブドメイン)"
  type        = string
}

variable "direct_access_cidrs" {
  description = "CloudFrontを経由せずEC2へ直接アクセスを許可するCIDR(レイテンシー比較用)"
  type        = list(string)
  default     = []
}
