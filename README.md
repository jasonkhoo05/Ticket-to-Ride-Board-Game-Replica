# FIT3077 Repository

This repository contains the Sprint 1, Sprint 2, and Sprint 3 work for the FIT3077 Ticket to Ride project. The main implementation is a Python/Tkinter prototype of a two-player Ticket to Ride game using the London map.

The project implements the basic Ticket to Ride gameplay flow, including:

- setting up the initial game state
- creating the London map with cities and routes
- dealing Train Car cards and Destination Tickets
- drawing Train Car cards
- claiming routes
- drawing Destination Tickets
- detecting the end-game condition
- calculating final scores and determining the winner

For Sprint 3, the project has been extended with three additional gameplay features:

- Ferry routes
- Player timer system
- Money system

The Ferry route extension introduces special routes that require Locomotive cards to claim. If a player does not have enough required Locomotive cards, they may use any three Train Car cards as a substitute for one required Locomotive card.

The Timer extension gives each player a fixed amount of time to think and perform their turns. When a player completes their turn, their timer pauses and the next player's timer starts. If a player's timer reaches zero, that player loses the game.

The Money System extension gives each player a starting amount of money. Players must spend money to claim routes, earn income from claimed routes at the end of each round, and pay increasing maintenance costs as the game progresses. If a player's money reaches zero or below, the player becomes bankrupt and loses the game.

Repository Organisation
.
-- README.md
-- game/
-- Sprint1/
-- Sprint2/
-- Sprint3/

The main application code is located in the game/ folder.
Sprint1/ includes our documents for sprint 1
Sprint2/ includes our documents for sprint 2
Sprint3/ includes my documents for sprint 3

How to Run the Main Prototype

Run the following command in a terminal from the repository root:

python -m game


Link to Contribution log on Google doc:
https://docs.google.com/spreadsheets/d/1Xk1h77-2c0J1S4uRfc4prczKmJShQtsY/edit?usp=drive_link&ouid=109923493699607164530&rtpof=true&sd=true