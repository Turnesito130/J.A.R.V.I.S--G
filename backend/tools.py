"""Allowlisted utility tools; never executes arbitrary code or shell commands."""
from __future__ import annotations
import ast, operator
from datetime import datetime, timezone

_OPS = {ast.Add:operator.add,ast.Sub:operator.sub,ast.Mult:operator.mul,ast.Div:operator.truediv,ast.FloorDiv:operator.floordiv,ast.Mod:operator.mod,ast.Pow:operator.pow,ast.USub:operator.neg,ast.UAdd:operator.pos}

def calculate(expression: str):
    if len(expression)>120: raise ValueError("La operación es demasiado larga.")
    tree=ast.parse(expression,mode="eval")
    def visit(node):
        if isinstance(node,ast.Expression): return visit(node.body)
        if isinstance(node,ast.Constant) and isinstance(node.value,(int,float)) and not isinstance(node.value,bool): return node.value
        if isinstance(node,ast.BinOp) and type(node.op) in _OPS:
            left,right=visit(node.left),visit(node.right)
            if isinstance(node.op,ast.Pow) and abs(right)>8: raise ValueError("Exponente demasiado grande.")
            result=_OPS[type(node.op)](left,right)
            if abs(result)>1e15: raise ValueError("Resultado fuera del límite permitido.")
            return result
        if isinstance(node,ast.UnaryOp) and type(node.op) in _OPS: return _OPS[type(node.op)](visit(node.operand))
        raise ValueError("Solo se permiten números y operaciones aritméticas básicas.")
    return visit(tree)

def run_tool(name: str, arguments: dict) -> dict:
    arguments=arguments or {}
    if name=="calculate": return {"tool":name,"result":calculate(str(arguments.get("expression","")))}
    if name=="word_count":
        value=str(arguments.get("text",""))
        if len(value)>20000: raise ValueError("El texto supera 20.000 caracteres.")
        return {"tool":name,"words":len(value.split()),"characters":len(value)}
    if name=="utc_time": return {"tool":name,"iso_utc":datetime.now(timezone.utc).isoformat()}
    raise ValueError("Herramienta no disponible. Operaciones permitidas: calculate, word_count, utc_time.")
