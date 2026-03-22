#!/bin/bash

echo "=== ORGANIZATION API TESTS ==="
echo ""

# Test 1: Create organization (admin only)
echo "Test 1: Create organization (admin only)"
curl -s -X POST http://127.0.0.1:8000/organizations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjo1LCJlbWFpbCI6ImFkbWluQGV4YW1wbGUuY29tIiwicm9sZV9pZCI6Miwicm9sZV9uYW1lIjoiYWRtaW4iLCJvcmdhbml6YXRpb25faWQiOjEsImV4cCI6MTc3Mzc5NzU0MX0.sJF1h3S5K2KZ8vPkQmXyZ9LjR7M8nK5V3L9pX2Q1r8A" \
  -d '{
    "name": "Tech Innovations Inc",
    "code": "TECH-001",
    "description": "Leading technology company",
    "email": "contact@techinnovations.com",
    "phone": "+1-555-0001",
    "address": "456 Tech Boulevard, Silicon Valley, CA"
  }' | python3 -m json.tool
echo ""

# Test 2: Create organization with duplicate name (should fail)
echo "Test 2: Create organization with duplicate name (should fail 400)"
curl -s -X POST http://127.0.0.1:8000/organizations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjo1LCJlbWFpbCI6ImFkbWluQGV4YW1wbGUuY29tIiwicm9sZV9pZCI6Miwicm9sZV9uYW1lIjoiYWRtaW4iLCJvcmdhbml6YXRpb25faWQiOjEsImV4cCI6MTc3Mzc5NzU0MX0.sJF1h3S5K2KZ8vPkQmXyZ9LjR7M8nK5V3L9pX2Q1r8A" \
  -d '{
    "name": "Tech Innovations Inc",
    "code": "TECH-002",
    "description": "Different code, same name"
  }' | python3 -m json.tool
echo ""

# Test 3: List all organizations (admin only)
echo "Test 3: List all organizations (admin only)"
curl -s -X GET http://127.0.0.1:8000/organizations \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjo1LCJlbWFpbCI6ImFkbWluQGV4YW1wbGUuY29tIiwicm9sZV9pZCI6Miwicm9sZV9uYW1lIjoiYWRtaW4iLCJvcmdhbml6YXRpb25faWQiOjEsImV4cCI6MTc3Mzc5NzU0MX0.sJF1h3S5K2KZ8vPkQmXyZ9LjR7M8nK5V3L9pX2Q1r8A" | python3 -m json.tool
echo ""

# Test 4: Get organization by ID
echo "Test 4: Get organization by ID (organization 1)"
curl -s -X GET http://127.0.0.1:8000/organizations/1 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjo1LCJlbWFpbCI6ImFkbWluQGV4YW1wbGUuY29tIiwicm9sZV9pZCI6Miwicm9sZV9uYW1lIjoiYWRtaW4iLCJvcmdhbml6YXRpb25faWQiOjEsImV4cCI6MTc3Mzc5NzU0MX0.sJF1h3S5K2KZ8vPkQmXyZ9LjR7M8nK5V3L9pX2Q1r8A" | python3 -m json.tool
echo ""

# Test 5: Update organization
echo "Test 5: Update organization (organization 1)"
curl -s -X PUT http://127.0.0.1:8000/organizations/1 \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjo1LCJlbWFpbCI6ImFkbWluQGV4YW1wbGUuY29tIiwicm9sZV9pZCI6Miwicm9sZV9uYW1lIjoiYWRtaW4iLCJvcmdhbml6YXRpb25faWQiOjEsImV4cCI6MTc3Mzc5NzU0MX0.sJF1h3S5K2KZ8vPkQmXyZ9LjR7M8nK5V3L9pX2Q1r8A" \
  -d '{
    "name": "Default Organization Updated",
    "email": "updated@default.org"
  }' | python3 -m json.tool
echo ""

# Test 6: Non-admin cannot create organization (should fail 403)
echo "Test 6: Non-admin cannot create organization (should fail 403)"
curl -s -X POST http://127.0.0.1:8000/organizations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoyLCJlbWFpbCI6ImNoYXJsaWVAZXhhbXBsZS5jb20iLCJyb2xlX2lkIjoxLCJyb2xlX25hbWUiOiJ1c2VyIiwiZXhwIjoxNzczNzk3NjQ4fQ.YPwxszG1oYaSQs1jnb2teJHMxMHNK-p4EC31MZwWSXA" \
  -d '{
    "name": "Unauthorized Org",
    "code": "UNAUTH-001"
  }' | python3 -m json.tool
echo ""

# Test 7: Non-admin cannot list organizations (should fail 403)
echo "Test 7: Non-admin cannot list organizations (should fail 403)"
curl -s -X GET http://127.0.0.1:8000/organizations \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoyLCJlbWFpbCI6ImNoYXJsaWVAZXhhbXBsZS5jb20iLCJyb2xlX2lkIjoxLCJyb2xlX25hbWUiOiJ1c2VyIiwiZXhwIjoxNzczNzk3NjQ4fQ.YPwxszG1oYaSQs1jnb2teJHMxMHNK-p4EC31MZwWSXA" | python3 -m json.tool
echo ""

# Test 8: Get non-existent organization (should fail 404)
echo "Test 8: Get non-existent organization (should fail 404)"
curl -s -X GET http://127.0.0.1:8000/organizations/999 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjo1LCJlbWFpbCI6ImFkbWluQGV4YW1wbGUuY29tIiwicm9sZV9pZCI6Miwicm9sZV9uYW1lIjoiYWRtaW4iLCJvcmdhbml6YXRpb25faWQiOjEsImV4cCI6MTc3Mzc5NzU0MX0.sJF1h3S5K2KZ8vPkQmXyZ9LjR7M8nK5V3L9pX2Q1r8A" | python3 -m json.tool
echo ""

# Test 9: Delete organization (admin only)
echo "Test 9: Try to delete organization 1 (should fail - has users)"
curl -s -X DELETE http://127.0.0.1:8000/organizations/1 \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjo1LCJlbWFpbCI6ImFkbWluQGV4YW1wbGUuY29tIiwicm9sZV9pZCI6Miwicm9sZV9uYW1lIjoiYWRtaW4iLCJvcmdhbml6YXRpb25faWQiOjEsImV4cCI6MTc3Mzc5NzU0MX0.sJF1h3S5K2KZ8vPkQmXyZ9LjR7M8nK5V3L9pX2Q1r8A" | python3 -m json.tool
echo ""

# Test 10: No authentication (should fail 401)
echo "Test 10: No authentication on organization endpoint (should fail 401)"
curl -s -X GET http://127.0.0.1:8000/organizations | python3 -m json.tool
echo ""

