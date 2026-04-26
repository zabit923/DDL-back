def camel_case_to_snake_case(input_str: str) -> str:
    chars = []
    for index, char in enumerate(input_str):
        if index and char.isupper():
            next_index = index + 1
            previous = input_str[index - 1]
            is_abbreviation = previous.isupper() and (
                next_index >= len(input_str) or input_str[next_index].isupper()
            )
            if not is_abbreviation:
                chars.append("_")
        chars.append(char.lower())
    return "".join(chars)


def to_camel(input_str: str) -> str:
    first, *rest = input_str.split("_")
    return first + "".join(part.capitalize() for part in rest)
