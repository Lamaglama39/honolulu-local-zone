"""Tests for viewer_info."""

import unittest

from aloha import BANNER, render_text, viewer_info


class ViewerInfoTest(unittest.TestCase):
    def test_cloudfront_ipv4(self):
        headers = {"CloudFront-Viewer-Address": "203.0.113.10:51234", "CloudFront-Viewer-City": "Honolulu"}
        via, viewer = viewer_info(headers, "130.176.0.1")
        self.assertEqual(via, "cloudfront")
        self.assertEqual(viewer["ip"], "203.0.113.10")
        self.assertEqual(viewer["city"], "Honolulu")

    def test_cloudfront_ipv6(self):
        _, viewer = viewer_info({"CloudFront-Viewer-Address": "2001:db8::1:443"}, "130.176.0.1")
        self.assertEqual(viewer["ip"], "2001:db8::1")

    def test_direct_uses_peer_address(self):
        via, viewer = viewer_info({}, "198.51.100.7")
        self.assertEqual(via, "direct")
        self.assertEqual(viewer["ip"], "198.51.100.7")
        self.assertIsNone(viewer["country"])


class RenderTextTest(unittest.TestCase):
    SERVER = {"region": "us-west-2", "availability_zone": "us-west-2-hnl-1a", "instance_type": "t3.xlarge"}

    def test_banner_rows_are_aligned(self):
        self.assertEqual(len({len(row) for row in BANNER.splitlines()}), 1)

    def test_shows_server_and_viewer_location(self):
        viewer = {"ip": "203.0.113.10", "city": "Honolulu", "region": "Hawaii", "country": "US"}
        text = render_text(self.SERVER, "cloudfront", viewer)
        self.assertIn("us-west-2-hnl-1a (us-west-2) / t3.xlarge", text)
        self.assertIn("Honolulu, Hawaii, US (via cloudfront)", text)

    def test_direct_access_falls_back_to_ip(self):
        viewer = {"ip": "198.51.100.7", "city": None, "region": None, "country": None}
        self.assertIn("viewer : 198.51.100.7 (via direct)", render_text(self.SERVER, "direct", viewer))


if __name__ == "__main__":
    unittest.main()
