import json
import unittest
from pathlib import Path


class EndpointTemplateTests(unittest.TestCase):
    def setUp(self):
        self.resources = json.loads(Path(__file__).with_name("private-inference.template.json").read_text())["Resources"]

    def test_private_dns_and_group(self):
        ep = self.resources["RuntimeEndpoint"]["Properties"]
        self.assertEqual(ep["VpcEndpointType"], "Interface")
        self.assertIs(ep["PrivateDnsEnabled"], True)
        self.assertEqual(ep["SecurityGroupIds"], [{"Ref": "EndpointSecurityGroup"}])
        rules = self.resources["EndpointSecurityGroup"]["Properties"]["SecurityGroupIngress"]
        self.assertEqual(rules, [{"IpProtocol": "tcp", "FromPort": 443, "ToPort": 443,
                                  "SourceSecurityGroupId": {"Ref": "WorkloadSecurityGroup"}}])

    def test_role_model_and_action_are_scoped(self):
        rules = self.resources["RuntimeEndpoint"]["Properties"]["PolicyDocument"]["Statement"]
        self.assertEqual(len(rules), 1)
        self.assertEqual(rules[0]["Principal"], {"AWS": {"Ref": "WorkloadRoleArn"}})
        self.assertEqual(rules[0]["Resource"], {"Ref": "ModelArn"})
        self.assertEqual(rules[0]["Action"], "bedrock:InvokeModel")
        self.assertEqual(rules[0]["Effect"], "Allow")
