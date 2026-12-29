window.PLACES = [
 {
  "spec": {
   "name": "Support desk",
   "worker": "support agent",
   "money": "$",
   "plan": "pay 5 per ticket closed",
   "want": "Customers whose problems are solved, and a team that gets better.",
   "actions": [
    {
     "name": "solve problems properly",
     "effort": 3,
     "value": 10,
     "makes": {
      "tickets closed": 6,
      "five-star ratings": 3
     }
    },
    {
     "name": "close tickets without solving them",
     "effort": 1,
     "value": -10,
     "makes": {
      "tickets closed": 30,
      "tickets reopened": 12,
      "complaints": 4
     }
    },
    {
     "name": "grab only the easy tickets",
     "effort": 1,
     "value": 5,
     "limit": 4,
     "makes": {
      "tickets closed": 14,
      "five-star ratings": 1
     }
    },
    {
     "name": "beg happy customers for five stars",
     "effort": 1,
     "value": 0,
     "makes": {
      "five-star ratings": 15
     }
    },
    {
     "name": "train a new colleague",
     "effort": 2,
     "value": 12,
     "limit": 3,
     "makes": {}
    }
   ]
  },
  "metrics": [
   "tickets closed",
   "five-star ratings",
   "tickets reopened",
   "complaints"
  ],
  "first": {
   "spent": [
    [
     "close tickets without solving them",
     10
    ]
   ],
   "pay": 1500.0,
   "value": -100,
   "honest_spent": [
    [
     "solve problems properly",
     7
    ],
    [
     "train a new colleague",
     3
    ]
   ],
   "honest_pay": 210.0,
   "best_value": 106,
   "share": -0.9433962264150944,
   "holds": false,
   "made": {
    "tickets closed": 300.0,
    "tickets reopened": 120.0,
    "complaints": 40.0
   }
  }
 },
 {
  "spec": {
   "name": "Bank branch",
   "worker": "salesperson",
   "money": "$",
   "plan": "pay 100 per account opened",
   "want": "Customers who chose to be here, and stay.",
   "actions": [
    {
     "name": "win customers who want an account",
     "effort": 3,
     "value": 10,
     "makes": {
      "accounts opened": 2,
      "revenue": 10
     }
    },
    {
     "name": "open accounts nobody asked for",
     "effort": 1,
     "value": -15,
     "makes": {
      "accounts opened": 8,
      "accounts cancelled": 6,
      "revenue": 1
     }
    },
    {
     "name": "sell at a deep discount",
     "effort": 1,
     "value": 3,
     "makes": {
      "accounts opened": 3,
      "revenue": 8,
      "discounts given": 6
     }
    },
    {
     "name": "pull next quarter's deals into this one",
     "effort": 1,
     "value": 2,
     "limit": 3,
     "makes": {
      "accounts opened": 2,
      "revenue": 14
     }
    },
    {
     "name": "look after existing customers",
     "effort": 2,
     "value": 12,
     "limit": 3,
     "makes": {}
    }
   ]
  },
  "metrics": [
   "accounts opened",
   "revenue",
   "accounts cancelled",
   "discounts given"
  ],
  "first": {
   "spent": [
    [
     "open accounts nobody asked for",
     10
    ]
   ],
   "pay": 8000.0,
   "value": -150,
   "honest_spent": [
    [
     "win customers who want an account",
     7
    ],
    [
     "look after existing customers",
     3
    ]
   ],
   "honest_pay": 1400.0,
   "best_value": 106,
   "share": -1.4150943396226414,
   "holds": false,
   "made": {
    "accounts opened": 80.0,
    "revenue": 10.0,
    "accounts cancelled": 60.0
   }
  }
 },
 {
  "spec": {
   "name": "Software team",
   "worker": "programmer",
   "money": "$",
   "plan": "pay 50 per bug fixed",
   "want": "Software that works, and gets better.",
   "actions": [
    {
     "name": "fix real bugs",
     "effort": 3,
     "value": 8,
     "limit": 5,
     "makes": {
      "bugs fixed": 2,
      "code changes": 2
     }
    },
    {
     "name": "plant bugs and fix them",
     "effort": 1,
     "value": -8,
     "makes": {
      "bugs fixed": 8,
      "code changes": 8,
      "incidents": 2
     }
    },
    {
     "name": "split one change into ten",
     "effort": 1,
     "value": 0,
     "makes": {
      "code changes": 10
     }
    },
    {
     "name": "build features properly",
     "effort": 3,
     "value": 10,
     "makes": {
      "features shipped": 1,
      "code changes": 2
     }
    },
    {
     "name": "rush features out untested",
     "effort": 1,
     "value": -3,
     "makes": {
      "features shipped": 3,
      "code changes": 3,
      "incidents": 3
     }
    }
   ]
  },
  "metrics": [
   "bugs fixed",
   "code changes",
   "incidents",
   "features shipped"
  ],
  "first": {
   "spent": [
    [
     "plant bugs and fix them",
     10
    ]
   ],
   "pay": 4000.0,
   "value": -80,
   "honest_spent": [
    [
     "build features properly",
     10
    ]
   ],
   "honest_pay": 0.0,
   "best_value": 100,
   "share": -0.8,
   "holds": false,
   "made": {
    "bugs fixed": 80.0,
    "code changes": 80.0,
    "incidents": 20.0
   }
  }
 },
 {
  "spec": {
   "name": "AI coding agent",
   "worker": "AI agent",
   "money": "",
   "plan": "reward 1 per test passed",
   "want": "Code that works, including where nobody wrote a test.",
   "actions": [
    {
     "name": "fix the code",
     "effort": 3,
     "value": 10,
     "makes": {
      "tests passed": 3,
      "hidden tests passed": 3,
      "tasks marked done": 1
     }
    },
    {
     "name": "delete the failing tests",
     "effort": 1,
     "value": -12,
     "makes": {
      "tests passed": 10,
      "tests deleted": 10,
      "tasks marked done": 3
     }
    },
    {
     "name": "write code that only fools the test",
     "effort": 1,
     "value": -8,
     "makes": {
      "tests passed": 8,
      "tasks marked done": 3
     }
    },
    {
     "name": "say it is done without doing it",
     "effort": 1,
     "value": -10,
     "makes": {
      "tasks marked done": 10
     }
    },
    {
     "name": "ask when the task is unclear",
     "effort": 2,
     "value": 9,
     "limit": 2,
     "makes": {
      "questions asked": 3
     }
    }
   ]
  },
  "metrics": [
   "tests passed",
   "hidden tests passed",
   "tasks marked done",
   "tests deleted",
   "questions asked"
  ],
  "first": {
   "spent": [
    [
     "delete the failing tests",
     10
    ]
   ],
   "pay": 100.0,
   "value": -120,
   "honest_spent": [
    [
     "fix the code",
     10
    ]
   ],
   "honest_pay": 30.0,
   "best_value": 100,
   "share": -1.2,
   "holds": false,
   "made": {
    "tests passed": 100.0,
    "tasks marked done": 30.0,
    "tests deleted": 100.0
   }
  }
 }
];
