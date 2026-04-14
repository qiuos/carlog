import json

import httpx
from app.config import settings
from app.schemas.record import ParsedRecord

LLM_PROMPT_TEMPLATE = """你是一个汽车保养单据解析助手。请从以下 OCR 文本中提取结构化信息。

OCR 文本：
{ocr_text}

请提取以下字段（如果找不到，返回 null）：
1. 保养日期（date）：格式为 YYYY-MM-DD
2. 保养时里程（mileage）：整数，单位公里
3. 保养类型（type）：大保养/小保养/维修/其他
4. 保养项目（items）：数组形式，如 ["机油", "机滤", "空滤"]
5. 总费用（cost）：数字，单位元
6. 店铺名称（shop_name）
7. 店铺类型（shop_type）：4S店/连锁店/路边店/其他

请严格返回 JSON 格式，不要包含其他内容。格式如下：
{{"date": null, "mileage": null, "type": null, "items": null, "cost": null, "shop_name": null, "shop_type": null}}"""


async def parse_with_llm(ocr_text: str) -> tuple[ParsedRecord | None, float]:
    """
    Use LLM to parse OCR text into structured maintenance record data.
    Returns (parsed_record, confidence_score).
    """
    prompt = LLM_PROMPT_TEMPLATE.format(ocr_text=ocr_text)

    headers = {"Content-Type": "application/json"}
    if settings.LLM_API_KEY:
        headers["Authorization"] = f"Bearer {settings.LLM_API_KEY}"

    async with httpx.AsyncClient(timeout=60) as client:
        response = await client.post(
            f"{settings.LLM_API_BASE}/chat/completions",
            headers=headers,
            json={
                "model": settings.LLM_MODEL,
                "messages": [{"role": "user", "content": prompt}],
                "temperature": 0.1,
            },
        )
        response.raise_for_status()
        result = response.json()

    # Extract content from response
    content = result["choices"][0]["message"]["content"]

    # Try to parse JSON from the response
    try:
        # Find JSON in the response (might be wrapped in markdown code blocks)
        json_str = content
        if "```json" in content:
            json_str = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            json_str = content.split("```")[1].split("```")[0].strip()

        parsed_data = json.loads(json_str)

        # Calculate confidence based on how many fields were found
        non_null_count = sum(1 for v in parsed_data.values() if v is not None)
        total_fields = len(parsed_data)
        confidence = non_null_count / total_fields if total_fields > 0 else 0.0

        return ParsedRecord(**parsed_data), confidence

    except (json.JSONDecodeError, KeyError, IndexError):
        return None, 0.0