# create_ecs

使用 Python 批量创建华为云 ECS（按截图参数：亚太-新加坡、可用区1、突发型 `i6.small.1`、40G 系统盘、5M 弹性公网 IP）。

## 1. 安装依赖

```bash
pip install huaweicloudsdkecs
```

## 2. 准备认证信息

脚本使用 AK/SK + Project ID 认证，请先设置：

```bash
export HUAWEICLOUD_SDK_AK='你的AK'
export HUAWEICLOUD_SDK_SK='你的SK'
export HUAWEICLOUD_SDK_PROJECT_ID='你的项目ID'
```

> `PROJECT_ID` 可在华为云控制台「我的凭证」中查看。

## 3. 执行批量创建

```bash
python create_ecs.py \
  --count 3 \
  --name-prefix ecs-dadf \
  --region ap-southeast-1 \
  --availability-zone ap-southeast-1a \
  --flavor-ref i6.small.1 \
  --image-ref <镜像ID> \
  --vpc-id <VPC_ID> \
  --subnet-id <SUBNET_ID> \
  --security-group-id <SECURITY_GROUP_ID> \
  --root-volume-type SAS \
  --root-volume-size 40 \
  --eip-bandwidth-size 5 \
  --key-name <密钥对名称>
```

如果你想用密码登录，可以把 `--key-name` 替换为 `--admin-pass`（两者必须二选一）。

## 4. 参数说明

- `--count`：一次创建的机器数量。
- `--flavor-ref`：规格 ID，截图对应突发型 `i6.small.1`。
- `--image-ref`：镜像 ID（必填）。
- `--vpc-id / --subnet-id / --security-group-id`：网络与安全组信息。
- `--eip-bandwidth-size`：弹性公网带宽，截图示例为 `5`（Mbit/s）。

## 5. 脚本文件

- `create_ecs.py`：批量创建 ECS 的主脚本。
