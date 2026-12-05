# ホノルルLocal Zone(us-west-2-hnl-1a)を有効化し、パブリックサブネットを1つ作る。
# リソースはすべてLocal Zoneに置くため、リージョン側(us-west-2a〜d)のサブネットは作らない。

# オプトアウトはAPIではできず、AWSサポートへの依頼が必要。Terraformから削除してもstateから外れるだけ。
resource "aws_ec2_availability_zone_group" "honolulu" {
  group_name    = "us-west-2-hnl-1"
  opt_in_status = "opted-in"
}

locals {
  zone = "${aws_ec2_availability_zone_group.honolulu.group_name}a"
}

resource "aws_vpc" "this" {
  cidr_block           = var.vpc_cidr
  enable_dns_support   = true
  enable_dns_hostnames = true

  tags = {
    Name = "${var.name_prefix}-vpc"
  }
}

# VPCの既定SG(同じSG内の全通信と全アウトバウンドを許可)は使わないので、ルールを空にしておく。
resource "aws_default_security_group" "this" {
  vpc_id = aws_vpc.this.id

  tags = {
    Name = "${var.name_prefix}-default-sg-unused"
  }
}

resource "aws_internet_gateway" "this" {
  vpc_id = aws_vpc.this.id

  tags = {
    Name = "${var.name_prefix}-igw"
  }
}

resource "aws_subnet" "public" {
  vpc_id            = aws_vpc.this.id
  cidr_block        = cidrsubnet(var.vpc_cidr, 8, 0)
  availability_zone = local.zone

  tags = {
    Name = "${var.name_prefix}-public"
  }
}

resource "aws_route_table" "public" {
  vpc_id = aws_vpc.this.id

  route {
    cidr_block = "0.0.0.0/0"
    gateway_id = aws_internet_gateway.this.id
  }

  tags = {
    Name = "${var.name_prefix}-public-rt"
  }
}

resource "aws_route_table_association" "public" {
  subnet_id      = aws_subnet.public.id
  route_table_id = aws_route_table.public.id
}
