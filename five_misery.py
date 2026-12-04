"""5 Misery game (Lab 8) - terminal version of the notebook solution.

Run from a terminal:  python five_misery.py

Plays the two required tests:
  1. the SmartPlayer (minimax) vs RandomPlayer
  2. the SmartPlayer (minimax) vs Human (you are X, move first, and type 1, 2 or 3)
"""
import os
import sys

# make `src` importable no matter which folder the script is started from
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.gameClass import Game
from src.algorithms import minimax_search
from src.players import smart_player, random_player


class MiseryState:
    """A state of the 5 Misery game:
    counter -- the last number said so far (the game starts at 1)
    to_move -- the player whose turn it is, 'X' or 'O'
    utility -- +1 if X has won, -1 if O has won, 0 while the game is not over"""

    def __init__(self, counter, to_move, utility=0):
        self.counter = counter
        self.to_move = to_move
        self.utility = utility

    def __repr__(self):
        return f"MiseryState(counter={self.counter}, to_move={self.to_move})"


class FiveMiseryGame(Game):
    """5 Misery: X and O take turns adding 1, 2 or 3 to a counter that starts at 1.
    The player who says 5 (or a number greater than 5) loses. 'X' plays first."""

    losingNumber = 5

    def __init__(self):
        self.initial = MiseryState(counter=1, to_move='X')

    def actions(self, state):
        """Say 1, 2 or 3 consecutive numbers = add 1, 2 or 3 to the counter.
        There are no moves once the game is over."""
        if self.is_terminal(state):
            return []
        return [1, 2, 3]

    def result(self, state, move):
        """Add move to the counter and give the turn to the other player."""
        player = state.to_move
        if player == 'X':
            nextPlayer = 'O'
        else:
            nextPlayer = 'X'

        newCounter = state.counter + move

        utility = 0
        if newCounter >= self.losingNumber:  # player said 5 (or more), so player loses
            if player == 'X':
                utility = -1  # O wins
            else:
                utility = +1  # X wins

        return MiseryState(counter=newCounter, to_move=nextPlayer, utility=utility)

    def utility(self, state, player):
        """+1 if player has won, -1 if player has lost, 0 if the game is not over."""
        if player == 'X':
            return state.utility
        return -state.utility

    def is_terminal(self, state):
        """The game is over once someone has said 5 (or more)."""
        return state.counter >= self.losingNumber


def play_five_misery(game, strategies, verbose=True):
    """Play one game of 5 Misery.
    strategies is a {player_name: player_function} dict, e.g. dict(X=smartPlayer, O=random_player).
    If verbose, print every turn like the example game scenario.
    Returns the final state: its .utility is +1 if X won and -1 if O won."""
    state = game.initial
    turn = 0
    if verbose:
        print(f"{'Turn':>4}  {'Player':<6}  {'Selected move':>13}  {'Counter':>7}  Result")

    while not game.is_terminal(state):
        turn += 1
        player = state.to_move
        move = strategies[player](game, state)
        state = game.result(state, move)

        if verbose:
            if game.is_terminal(state):
                outcome = f"{player} loses"
            else:
                outcome = "Continue"
            print(f"{turn:>4}  {player:<6}  {'+' + str(move):>13}  {state.counter:>7}  {outcome}")

    if verbose:
        if state.utility == 1:
            print("Winner: X")
        else:
            print("Winner: O")
    return state


def human_player(game, state):
    """A player who types the next move (1, 2 or 3) on the keyboard."""
    legalMoves = game.actions(state)
    while True:
        answer = input(f"Counter is {state.counter}. Player {state.to_move}, how many numbers do you say (1, 2 or 3)? ")
        answer = answer.strip()
        if answer.isdigit() and int(answer) in legalMoves:
            return int(answer)
        print(f"'{answer}' is not a legal move - please type 1, 2 or 3.")


if __name__ == "__main__":
    fiveMisery = FiveMiseryGame()
    smartPlayer = smart_player(minimax_search)  # the SmartPlayer plays the move returned by minimax_search

    try:
        print("=== The SmartPlayer (X) vs RandomPlayer (O) ===")
        play_five_misery(fiveMisery, dict(X=smartPlayer, O=random_player))

        print()
        print("=== Human (X) vs the SmartPlayer (O) - you move first ===")
        play_five_misery(fiveMisery, dict(X=human_player, O=smartPlayer))
    except (KeyboardInterrupt, EOFError):
        print("\nGame stopped.")
