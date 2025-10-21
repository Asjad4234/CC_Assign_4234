"""
LL(1) Predictive Parser Implementation
This module implements a complete LL(1) parser with all required features:
- Grammar reading from file
- Left recursion elimination
- Left factoring
- FIRST, FOLLOW, and NULLABLE sets computation
- Predictive parsing table construction
- Conflict detection
- Parsing process with detailed trace
- Parse tree construction
"""

import re
from collections import defaultdict, deque
from typing import Dict, List, Set, Tuple, Optional

class LL1Parser:
    def __init__(self):
        self.grammar = {}
        self.start_symbol = None
        self.terminals = set()
        self.non_terminals = set()
        self.first_sets = {}
        self.follow_sets = {}
        self.nullable_sets = set()
        self.parsing_table = {}
        self.conflicts = []
        
    def read_grammar_from_file(self, filename: str):
        """Read grammar from a text file"""
        try:
            with open(filename, 'r') as file:
                lines = file.readlines()
            
            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue
                    
                if '->' in line:
                    parts = line.split('->')
                    if len(parts) == 2:
                        lhs = parts[0].strip()
                        rhs = parts[1].strip()
                        
                        if not self.start_symbol:
                            self.start_symbol = lhs
                        
                        if lhs not in self.grammar:
                            self.grammar[lhs] = []
                        
                        # Split by | for multiple productions
                        productions = [prod.strip() for prod in rhs.split('|')]
                        for prod in productions:
                            if prod == 'ε' or prod == 'epsilon':
                                self.grammar[lhs].append(['ε'])
                            else:
                                symbols = prod.split()
                                self.grammar[lhs].append(symbols)
            
            # Extract terminals and non-terminals
            self.non_terminals = set(self.grammar.keys())
            for productions in self.grammar.values():
                for production in productions:
                    for symbol in production:
                        if symbol != 'ε' and symbol not in self.non_terminals:
                            self.terminals.add(symbol)
            
            print("Grammar loaded successfully!")
            self.print_grammar()
            
        except FileNotFoundError:
            print(f"Error: File '{filename}' not found.")
        except Exception as e:
            print(f"Error reading grammar: {e}")
    
    def print_grammar(self):
        """Print the current grammar"""
        print("\n=== GRAMMAR ===")
        for lhs, productions in self.grammar.items():
            rhs_str = " | ".join([" ".join(prod) for prod in productions])
            print(f"{lhs} -> {rhs_str}")
    
    def eliminate_left_recursion(self):
        """Eliminate left recursion from the grammar"""
        print("\n=== ELIMINATING LEFT RECURSION ===")
        new_grammar = {}
        
        for A in list(self.grammar.keys()):
            new_grammar[A] = []
            alpha_productions = []
            beta_productions = []
            
            for production in self.grammar[A]:
                if production and production[0] == A:
                    # Left recursive: A -> Aα
                    alpha_productions.append(production[1:])
                else:
                    # Non-left recursive: A -> β
                    beta_productions.append(production)
            
            if alpha_productions:
                # Create new non-terminal A'
                A_prime = A + "'"
                self.non_terminals.add(A_prime)
                
                # A -> βA'
                for beta in beta_productions:
                    new_grammar[A].append(beta + [A_prime])
                
                # A' -> αA' | ε
                new_grammar[A_prime] = []
                for alpha in alpha_productions:
                    new_grammar[A_prime].append(alpha + [A_prime])
                new_grammar[A_prime].append(['ε'])
                
                print(f"Eliminated left recursion for {A}:")
                print(f"  {A} -> {' | '.join([' '.join(prod) for prod in new_grammar[A]])}")
                print(f"  {A_prime} -> {' | '.join([' '.join(prod) for prod in new_grammar[A_prime]])}")
            else:
                new_grammar[A] = self.grammar[A]
        
        self.grammar = new_grammar
        print("Left recursion elimination completed!")
    
    def apply_left_factoring(self):
        """Apply left factoring to the grammar"""
        print("\n=== APPLYING LEFT FACTORING ===")
        new_grammar = {}
        
        for A in self.grammar:
            new_grammar[A] = []
            productions = self.grammar[A]
            
            # Group productions by common prefix
            prefix_groups = defaultdict(list)
            for production in productions:
                if production:
                    first_symbol = production[0]
                    prefix_groups[first_symbol].append(production)
            
            for prefix, group in prefix_groups.items():
                if len(group) > 1:
                    # Multiple productions with same prefix
                    common_prefix = []
                    min_len = min(len(prod) for prod in group)
                    
                    for i in range(min_len):
                        if all(prod[i] == group[0][i] for prod in group):
                            common_prefix.append(group[0][i])
                        else:
                            break
                    
                    if common_prefix:
                        # Create new non-terminal for factored part
                        A_prime = A + "'"
                        counter = 1
                        while A_prime in self.non_terminals:
                            A_prime = A + "'" + str(counter)
                            counter += 1
                        
                        self.non_terminals.add(A_prime)
                        
                        # A -> αA'
                        new_grammar[A].append(common_prefix + [A_prime])
                        
                        # A' -> β1 | β2 | ... | ε
                        new_grammar[A_prime] = []
                        for production in group:
                            remaining = production[len(common_prefix):]
                            if remaining:
                                new_grammar[A_prime].append(remaining)
                            else:
                                new_grammar[A_prime].append(['ε'])
                        
                        print(f"Left factored {A}:")
                        print(f"  {A} -> {' '.join(common_prefix)} {A_prime}")
                        print(f"  {A_prime} -> {' | '.join([' '.join(prod) for prod in new_grammar[A_prime]])}")
                    else:
                        new_grammar[A].extend(group)
                else:
                    new_grammar[A].extend(group)
        
        self.grammar = new_grammar
        print("Left factoring completed!")
    
    def compute_nullable_sets(self):
        """Compute NULLABLE sets"""
        print("\n=== COMPUTING NULLABLE SETS ===")
        self.nullable_sets = set()
        changed = True
        
        while changed:
            changed = False
            for A in self.non_terminals:
                if A not in self.nullable_sets:
                    for production in self.grammar.get(A, []):
                        if production == ['ε'] or all(symbol in self.nullable_sets for symbol in production):
                            self.nullable_sets.add(A)
                            changed = True
                            break
        
        print("NULLABLE sets:", self.nullable_sets)
    
    def compute_first_sets(self):
        """Compute FIRST sets for all symbols"""
        print("\n=== COMPUTING FIRST SETS ===")
        self.first_sets = {}
        
        # Initialize FIRST sets
        for symbol in self.terminals | self.non_terminals:
            if symbol in self.terminals:
                self.first_sets[symbol] = {symbol}
            else:
                self.first_sets[symbol] = set()
        
        # Initialize FIRST set for epsilon
        self.first_sets['ε'] = {'ε'}
        
        # Add ε to FIRST sets for nullable non-terminals
        for A in self.nullable_sets:
            self.first_sets[A].add('ε')
        
        # Iterate until no changes
        changed = True
        while changed:
            changed = False
            for A in self.non_terminals:
                for production in self.grammar.get(A, []):
                    old_size = len(self.first_sets[A])
                    
                    # Add FIRST(α) to FIRST(A) where A -> α
                    i = 0
                    while i < len(production):
                        symbol = production[i]
                        self.first_sets[A].update(self.first_sets[symbol] - {'ε'})
                        
                        if 'ε' not in self.first_sets[symbol]:
                            break
                        i += 1
                    
                    # If all symbols in production are nullable, add ε
                    if all(symbol in self.nullable_sets for symbol in production):
                        self.first_sets[A].add('ε')
                    
                    if len(self.first_sets[A]) > old_size:
                        changed = True
        
        for symbol, first_set in self.first_sets.items():
            print(f"FIRST({symbol}) = {{{', '.join(sorted(first_set))}}}")
    
    def compute_follow_sets(self):
        """Compute FOLLOW sets for all non-terminals"""
        print("\n=== COMPUTING FOLLOW SETS ===")
        self.follow_sets = {A: set() for A in self.non_terminals}
        
        # Add $ to FOLLOW of start symbol
        self.follow_sets[self.start_symbol].add('$')
        
        changed = True
        while changed:
            changed = False
            for A in self.non_terminals:
                for production in self.grammar.get(A, []):
                    for i, symbol in enumerate(production):
                        if symbol in self.non_terminals:
                            old_size = len(self.follow_sets[symbol])
                            
                            # Add FIRST(β) to FOLLOW(B) where A -> αBβ
                            beta = production[i+1:]
                            if beta:
                                first_beta = self.first_of_string(beta)
                                self.follow_sets[symbol].update(first_beta - {'ε'})
                                
                                # If ε ∈ FIRST(β), add FOLLOW(A) to FOLLOW(B)
                                if 'ε' in first_beta:
                                    self.follow_sets[symbol].update(self.follow_sets[A])
                            else:
                                # A -> αB, add FOLLOW(A) to FOLLOW(B)
                                self.follow_sets[symbol].update(self.follow_sets[A])
                            
                            if len(self.follow_sets[symbol]) > old_size:
                                changed = True
        
        for A, follow_set in self.follow_sets.items():
            print(f"FOLLOW({A}) = {{{', '.join(sorted(follow_set))}}}")
    
    def first_of_string(self, string: List[str]) -> Set[str]:
        """Compute FIRST set for a string of symbols"""
        if not string:
            return {'ε'}
        
        first_set = set()
        i = 0
        while i < len(string):
            symbol = string[i]
            first_set.update(self.first_sets[symbol] - {'ε'})
            
            if 'ε' not in self.first_sets[symbol]:
                break
            i += 1
        
        if i == len(string):
            first_set.add('ε')
        
        return first_set
    
    def construct_parsing_table(self):
        """Construct the predictive parsing table"""
        print("\n=== CONSTRUCTING PARSING TABLE ===")
        self.parsing_table = {}
        self.conflicts = []
        
        for A in self.non_terminals:
            self.parsing_table[A] = {}
            for a in self.terminals | {'$'}:
                self.parsing_table[A][a] = []
        
        for A in self.non_terminals:
            for production in self.grammar.get(A, []):
                first_alpha = self.first_of_string(production)
                
                # Add A -> α to M[A, a] for each a in FIRST(α)
                for a in first_alpha:
                    if a != 'ε':
                        if self.parsing_table[A][a]:
                            self.conflicts.append(f"Conflict: M[{A}, {a}] already contains {self.parsing_table[A][a]}, trying to add {production}")
                        self.parsing_table[A][a] = production
                
                # If ε ∈ FIRST(α), add A -> α to M[A, b] for each b in FOLLOW(A)
                if 'ε' in first_alpha:
                    for b in self.follow_sets[A]:
                        if self.parsing_table[A][b]:
                            self.conflicts.append(f"Conflict: M[{A}, {b}] already contains {self.parsing_table[A][b]}, trying to add {production}")
                        self.parsing_table[A][b] = production
        
        # Print parsing table
        print("\nPredictive Parsing Table:")
        print("=" * 50)
        terminals_list = sorted(list(self.terminals) + ['$'])
        print(f"{'':<10}", end="")
        for t in terminals_list:
            print(f"{t:<15}", end="")
        print()
        
        for A in self.non_terminals:
            print(f"{A:<10}", end="")
            for t in terminals_list:
                entry = self.parsing_table[A][t]
                if entry:
                    entry_str = f"{A}->{' '.join(entry)}"
                    print(f"{entry_str:<15}", end="")
                else:
                    print(f"{'':<15}", end="")
            print()
        
        if self.conflicts:
            print(f"\nCONFLICTS DETECTED ({len(self.conflicts)}):")
            for conflict in self.conflicts:
                print(f"  {conflict}")
            print("Grammar is NOT LL(1)")
        else:
            print("\nNo conflicts detected. Grammar is LL(1)")
    
    def parse_input(self, input_string: str):
        """Perform predictive parsing on the input string"""
        print(f"\n=== PARSING INPUT: '{input_string}' ===")
        
        if self.conflicts:
            print("Cannot parse due to conflicts in parsing table.")
            return False, []
        
        # Add $ to end of input
        input_tokens = input_string.split() + ['$']
        stack = ['$', self.start_symbol]
        
        parsing_steps = []
        step = 0
        
        while stack:
            step += 1
            current_stack = ' '.join(stack)
            current_input = ' '.join(input_tokens)
            
            if not stack or not input_tokens:
                action = "ERROR: Empty stack or input"
                parsing_steps.append([step, current_stack, current_input, action, ""])
                break
            
            top = stack[-1]
            current_input_symbol = input_tokens[0]
            
            if top == current_input_symbol:
                if top == '$':
                    action = "ACCEPT"
                    parsing_steps.append([step, current_stack, current_input, action, ""])
                    break
                else:
                    action = f"MATCH {top}"
                    stack.pop()
                    input_tokens.pop(0)
                    parsing_steps.append([step, current_stack, current_input, action, ""])
            
            elif top in self.terminals:
                action = f"ERROR: Terminal mismatch - expected {top}, got {current_input_symbol}"
                parsing_steps.append([step, current_stack, current_input, action, ""])
                break
            
            elif top in self.non_terminals:
                production = self.parsing_table[top].get(current_input_symbol, [])
                if not production:
                    action = f"ERROR: No production for {top} on {current_input_symbol}"
                    parsing_steps.append([step, current_stack, current_input, action, ""])
                    break
                else:
                    action = f"EXPAND {top} -> {' '.join(production)}"
                    stack.pop()
                    if production != ['ε']:
                        stack.extend(reversed(production))
                    parsing_steps.append([step, current_stack, current_input, action, f"{top} -> {' '.join(production)}"])
            
            else:
                action = f"ERROR: Unknown symbol {top}"
                parsing_steps.append([step, current_stack, current_input, action, ""])
                break
        
        # Print parsing steps
        print("\nParsing Steps:")
        print("=" * 80)
        print(f"{'Step':<6} {'Stack':<20} {'Input':<20} {'Action':<30} {'Rule':<15}")
        print("-" * 80)
        
        for step_info in parsing_steps:
            step_num, stack_str, input_str, action, rule = step_info
            print(f"{step_num:<6} {stack_str:<20} {input_str:<20} {action:<30} {rule:<15}")
        
        # Check if parsing was successful
        success = (stack == ['$'] and input_tokens == ['$'])
        print(f"\nResult: {'ACCEPTED' if success else 'REJECTED'}")
        
        return success, parsing_steps
    
    def build_parse_tree(self, parsing_steps: List[List]):
        """Build parse tree from parsing steps"""
        print("\n=== PARSE TREE CONSTRUCTION ===")
        
        if not parsing_steps:
            print("No parsing steps available for tree construction.")
            return
        
        # Extract rules used in parsing
        rules_used = []
        for step in parsing_steps:
            if len(step) > 4 and step[4]:  # If rule is present
                rules_used.append(step[4])
        
        print("Rules used in parsing:")
        for i, rule in enumerate(rules_used, 1):
            print(f"  {i}. {rule}")
        
        print("\nParse Tree (top-down construction):")
        print("Start with start symbol and apply rules in order:")
        print(f"  {self.start_symbol}")
        
        # Simple tree visualization
        current_level = [self.start_symbol]
        level = 0
        
        for rule in rules_used:
            if '->' in rule:
                lhs, rhs = rule.split(' -> ')
                rhs_symbols = rhs.split()
                
                print(f"  Apply: {rule}")
                level += 1
                indent = "  " * level
                
                if rhs_symbols != ['ε']:
                    print(f"{indent}Children: {' '.join(rhs_symbols)}")
                else:
                    print(f"{indent}ε (empty production)")
        
        print(f"\nFinal parse tree shows the derivation of the input string.")


def main():
    """Main function to run the LL(1) parser"""
    parser = LL1Parser()
    
    # Read grammar from file
    grammar_file = input("Enter grammar file path (or press Enter for default 'grammar1.txt'): ").strip()
    if not grammar_file:
        grammar_file = "grammar1.txt"
    
    parser.read_grammar_from_file(grammar_file)
    
    if not parser.grammar:
        print("No grammar loaded. Exiting.")
        return
    
    # Perform grammar transformations
    parser.eliminate_left_recursion()
    parser.apply_left_factoring()
    
    # Compute sets
    parser.compute_nullable_sets()
    parser.compute_first_sets()
    parser.compute_follow_sets()
    
    # Construct parsing table
    parser.construct_parsing_table()
    
    # Get input string from user
    input_string = input("\nEnter input string to parse: ").strip()
    
    if input_string:
        # Parse the input
        success, steps = parser.parse_input(input_string)
        
        # Build parse tree
        parser.build_parse_tree(steps)
    else:
        print("No input string provided.")


if __name__ == "__main__":
    main()
