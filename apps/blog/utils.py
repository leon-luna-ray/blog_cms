import markdown


def render_markdown(value):
    r"""
    Render markdown, with LaTeX in $$...$$ (block) and \(...\) (inline).

    Single dollars are left alone so that prices are not read as math.
    """
    return markdown.markdown(
        value,
        extensions=["extra", "mdx_math"],
        output_format="html",
    )
