from itertools import product

from domain.fuzzy_set import FuzzySet
from domain.knowledge_base import KnowledgeBase
from domain.rule_table import RuleTable
from operations import bounded_product_t_norm, lukasevich_implication


class BackwardInferenceEngine:
    def __init__(self, kb: KnowledgeBase):
        self._kb = kb
        self._rule = kb.rule_table
        self._conseq = kb.consequent

    @staticmethod
    def _get_upper_bounds(rule: RuleTable, conseq: FuzzySet):
        x_elements = rule.x_elements
        y_elements = rule.y_elements
        return {
            x: min(
                lukasevich_implication(rule.degree(x, y), conseq.get_membership(y))
                for y in y_elements
            )
            for x in x_elements
        }

    @staticmethod
    def _minimize(covers):
        return [s for s in covers if not any(t < s for t in covers)]

    def solve(self):
        greatest = BackwardInferenceEngine._get_upper_bounds(self._rule, self._conseq)
        candidates = []
        for y in self._rule.y_elements:
            degree = self._conseq.get_membership(y)
            if self._conseq.get_membership(y) > 0:
                vars = [
                    x
                    for x in self._rule.x_elements
                    if bounded_product_t_norm(greatest[x], self._rule.degree(x, y))
                    == degree
                ]
                if not vars:
                    return None
                candidates.append(vars)
        covers: set = {frozenset(c) for c in product(*candidates)}
        minimized = BackwardInferenceEngine._minimize(covers)
        order = {x: i for i, x in enumerate(self._rule.x_elements)}
        key = lambda cover: tuple(sorted(order[x] for x in cover))
        return (greatest, sorted(covers, key=key), sorted(minimized, key=key))
