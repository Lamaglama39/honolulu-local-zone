# ホノルルLocal Zoneのハワイアンなサーバー

ホノルルLocal Zone(us-west-2-hnl-1a)に、アクセス元の情報と動いているゾーンを返すサーバーを立てる検証環境です。

## 構成

![構成図](docs/honolulu-local-zone-architecture.drawio.png)

- `app/`: Python標準ライブラリだけで書いたHTTPサーバー(`aloha.py`)とテスト
- `terraform/`: Local Zoneの有効化、VPC、EC2、CloudFront、カスタムドメイン(ACM、Route 53)、WAF
- `scripts/measure.py`: CloudFront経由、EC2に直接、オレゴンと東京のEC2 APIへのTCP接続時間とTTFBを計測するスクリプト
- `docs/`: 構成図(`.drawio.png`には図のデータが埋め込まれていて、draw.ioでそのまま編集できる)

CloudFrontのオリジンは、ホノルルLocal Zoneのパブリックサブネットに置いたEC2です。
最初はALBとNATインスタンスを使う構成でしたが、ホノルルLocal ZoneのALBがプロビジョニング中のまま終わらなかったため、ALBを外しました。
最初の構成の図は`docs/honolulu-local-zone-architecture-initial.drawio.png`です。

## 前提

- Terraform 1.10以上
- カスタムドメインを作るRoute 53のパブリックホストゾーン
- Local Zoneのオプトアウトは API ではできず、AWSサポートへの依頼が必要です。`terraform destroy`してもオプトインのままになります

## 手順

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars  # ホストゾーン、ドメイン、直接アクセスを許可するIPを書く
terraform init
terraform apply

curl -s "$(terraform output -raw url)"                                # アスキーアートと要約
curl -s -H 'Accept: application/json' "$(terraform output -raw url)"  # 詳しい情報をJSONで

# 片付け
terraform destroy
```

ホノルルLocal ZoneはT3の容量が少なく、2026-12-05時点ではt3.mediumが`InsufficientInstanceCapacity`で起動できませんでした。
起動できない場合は、`terraform.tfvars`で`instance_type`を変えてください(検証時はt3.xlarge)。

## レイテンシーの計測

接続先ごとにcurlを20回実行し、TCP接続時間(`time_connect - time_namelookup`)とTTFB(`time_starttransfer`)の中央値を出します。

```bash
python3 scripts/measure.py "$(terraform -chdir=terraform output -raw url)/" "$(terraform -chdir=terraform output -raw app_url)/"
```

EC2への直接アクセスは、`direct_access_cidrs`に接続元のIPを入れておく必要があります。

## テスト

```bash
cd app
python3 -m unittest -v test_aloha
```

## セキュリティ上の割り切り

検証用の短期間の環境として、次の点は割り切っています。

- EC2のセキュリティグループはCloudFrontのマネージドプレフィックスリストで絞っているだけなので、他人のCloudFrontディストリビューション経由でWAFを迂回できる
- CloudFrontからEC2へはHTTPで接続する
- 1つのLocal Zoneにすべて置いているため、ゾーン障害時の可用性はない

## 費用の目安(2026-12-05時点、オンデマンド)

- t3.xlarge: $0.2579/時
- WAF: Web ACL 1つとルール2つの月額(時間で按分)、リクエスト料金
- パブリックIPv4アドレス、EBS(gp2)、CloudFrontのリクエスト料金
