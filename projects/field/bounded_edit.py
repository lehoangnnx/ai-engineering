"""Reconstruct one pure integer expression. Never interpolate raw model text into a file."""
import ast


def expression(text):
    if type(text) is not str or not 1 <= len(text) <= 180:
        raise ValueError("length")
    try:
        tree = ast.parse(text,mode="eval")
    except (ValueError,SyntaxError):
        raise ValueError("syntax") from None
    if len(list(ast.walk(tree))) > 50:
        raise ValueError("complexity")

    def rebuild(node):
        if isinstance(node,ast.Name) and node.id in {"price","qty","discount"}:
            return node.id
        if isinstance(node,ast.Constant) and type(node.value) is int and 0<=node.value<=100:
            return str(node.value)
        if isinstance(node,ast.BinOp):
            op = {ast.Add:"+",ast.Sub:"-",ast.Mult:"*",ast.FloorDiv:"//"}.get(type(node.op))
            if op is not None:
                if op=="//" and not (isinstance(node.right,ast.Constant) and
                                     type(node.right.value) is int and 0<node.right.value<=100):
                    raise ValueError("denominator")
                return f"({rebuild(node.left)} {op} {rebuild(node.right)})"
        raise ValueError("unsupported node")
    return rebuild(tree.body)
