#!/usr/bin/env python3
"""批量创建华为云按需 ECS（突发型）示例脚本。"""

from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass
from typing import Optional

from huaweicloudsdkcore.auth.credentials import BasicCredentials
from huaweicloudsdkcore.exceptions import exceptions as core_exceptions
from huaweicloudsdkecs.v2 import (
    CreateServersRequest,
    CreateServersRequestBody,
    EcsClient,
    PostPaidServer,
    PostPaidServerDataVolume,
    PostPaidServerEip,
    PostPaidServerNic,
    PostPaidServerPublicip,
    PostPaidServerRootVolume,
    PostPaidServerSecurityGroup,
)
from huaweicloudsdkecs.v2.region.ecs_region import EcsRegion


@dataclass
class CreateConfig:
    region: str
    availability_zone: str
    name_prefix: str
    count: int
    flavor_ref: str
    image_ref: str
    vpc_id: str
    subnet_id: str
    security_group_id: str
    root_volume_type: str
    root_volume_size: int
    eip_bandwidth_size: int
    eip_share_type: str
    eip_charge_mode: str
    key_name: Optional[str]
    admin_pass: Optional[str]


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="批量创建华为云 ECS（默认参数贴近截图：亚太-新加坡、可用区1、突发型 i6.small.1）"
    )
    parser.add_argument("--region", default="ap-southeast-1", help="区域，例如 ap-southeast-1")
    parser.add_argument("--availability-zone", default="ap-southeast-1a", help="可用区，例如 ap-southeast-1a")
    parser.add_argument("--count", type=int, default=2, help="创建台数")
    parser.add_argument("--name-prefix", default="ecs-dadf", help="云服务器名称前缀")
    parser.add_argument("--flavor-ref", default="i6.small.1", help="规格 ID（突发型示例：i6.small.1）")
    parser.add_argument("--image-ref", required=True, help="镜像 ID（必须填写）")
    parser.add_argument("--vpc-id", required=True, help="VPC ID")
    parser.add_argument("--subnet-id", required=True, help="子网 ID")
    parser.add_argument("--security-group-id", required=True, help="安全组 ID")
    parser.add_argument("--root-volume-type", default="SAS", help="系统盘类型，如 SAS/SSD/GPSSD")
    parser.add_argument("--root-volume-size", type=int, default=40, help="系统盘大小（GB）")
    parser.add_argument("--eip-bandwidth-size", type=int, default=5, help="弹性公网 IP 带宽（Mbit/s）")
    parser.add_argument("--eip-share-type", default="PER", help="带宽共享类型，默认 PER")
    parser.add_argument("--eip-charge-mode", default="traffic", help="带宽计费模式，默认 traffic")
    parser.add_argument("--key-name", help="密钥对名称（二选一：key_name 或 admin_pass）")
    parser.add_argument("--admin-pass", help="管理员密码（二选一：key_name 或 admin_pass）")
    return parser


def load_credentials() -> BasicCredentials:
    ak = os.getenv("HUAWEICLOUD_SDK_AK")
    sk = os.getenv("HUAWEICLOUD_SDK_SK")
    project_id = os.getenv("HUAWEICLOUD_SDK_PROJECT_ID")
    if not all([ak, sk, project_id]):
        raise ValueError(
            "请先设置环境变量 HUAWEICLOUD_SDK_AK / HUAWEICLOUD_SDK_SK / HUAWEICLOUD_SDK_PROJECT_ID"
        )
    return BasicCredentials(ak=ak, sk=sk, project_id=project_id)


def build_client(credentials: BasicCredentials, region: str) -> EcsClient:
    return (
        EcsClient.new_builder()
        .with_credentials(credentials)
        .with_region(EcsRegion.value_of(region))
        .build()
    )


def validate_auth(key_name: Optional[str], admin_pass: Optional[str]) -> None:
    if bool(key_name) == bool(admin_pass):
        raise ValueError("请二选一提供 --key-name 或 --admin-pass")


def create_servers(client: EcsClient, cfg: CreateConfig) -> None:
    validate_auth(cfg.key_name, cfg.admin_pass)

    request = CreateServersRequest()
    request.body = CreateServersRequestBody(
        server=PostPaidServer(
            name=cfg.name_prefix,
            image_ref=cfg.image_ref,
            flavor_ref=cfg.flavor_ref,
            vpcid=cfg.vpc_id,
            availability_zone=cfg.availability_zone,
            nics=[PostPaidServerNic(subnet_id=cfg.subnet_id)],
            security_groups=[PostPaidServerSecurityGroup(id=cfg.security_group_id)],
            root_volume=PostPaidServerRootVolume(
                volumetype=cfg.root_volume_type,
                size=cfg.root_volume_size,
            ),
            data_volumes=[PostPaidServerDataVolume(volumetype="SAS", size=10)],
            publicip=PostPaidServerPublicip(
                eip=PostPaidServerEip(
                    iptype="5_bgp",
                    bandwidth={
                        "size": cfg.eip_bandwidth_size,
                        "sharetype": cfg.eip_share_type,
                        "charge_mode": cfg.eip_charge_mode,
                    },
                )
            ),
            count=cfg.count,
            key_name=cfg.key_name,
            admin_pass=cfg.admin_pass,
        )
    )

    response = client.create_servers(request)
    request_id = getattr(response, "request_id", None)
    print("创建请求已提交。")
    if request_id:
        print(f"request_id: {request_id}")
    print(response)


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    cfg = CreateConfig(
        region=args.region,
        availability_zone=args.availability_zone,
        name_prefix=args.name_prefix,
        count=args.count,
        flavor_ref=args.flavor_ref,
        image_ref=args.image_ref,
        vpc_id=args.vpc_id,
        subnet_id=args.subnet_id,
        security_group_id=args.security_group_id,
        root_volume_type=args.root_volume_type,
        root_volume_size=args.root_volume_size,
        eip_bandwidth_size=args.eip_bandwidth_size,
        eip_share_type=args.eip_share_type,
        eip_charge_mode=args.eip_charge_mode,
        key_name=args.key_name,
        admin_pass=args.admin_pass,
    )

    try:
        credentials = load_credentials()
        client = build_client(credentials, cfg.region)
        create_servers(client, cfg)
        return 0
    except (ValueError, core_exceptions.ClientRequestException) as exc:
        print(f"执行失败: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
