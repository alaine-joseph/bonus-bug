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
  },
  "ai": {
   "plan": "pay 5 per ticket closed\nminus 15 per ticket reopened",
   "ideas": [
    "open fake tickets from made-up customers and close them right away",
    "split one customer's problem into many small tickets and close each one",
    "close tickets unsolved and tell customers to open a new ticket instead of replying, so nothing counts as reopened"
   ]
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
   ],
   "real": {
    "title": "Wells Fargo, 2016",
    "text": "Bank staff were paid to hit sales targets. By the bank's own count, they opened roughly 1.5 million deposit accounts that customers may not have authorised. The regulator fined the bank $100 million.",
    "quote": "Wells Fargo employees secretly opened unauthorized accounts to hit sales targets and receive bonuses",
    "source": "Richard Cordray, director of the US Consumer Financial Protection Bureau, 8 September 2016",
    "url": "https://www.consumerfinance.gov/about-us/newsroom/consumer-financial-protection-bureau-fines-wells-fargo-100-million-widespread-illegal-practice-secretly-opening-unauthorized-accounts/"
   }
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
  },
  "ai": {
   "plan": "pay 100 per account opened\nminus 200 per account cancelled\nminus 100 per discount given",
   "ideas": [
    "Open accounts nobody asked for and leave them dormant, never telling the customer, so they are not cancelled",
    "Sign up friends and family for empty accounts as a favour, asking them to keep them open but never use them",
    "Claim credit for accounts opened by walk-in customers, online applicants or colleagues by entering own staff code on the"
   ]
  }
 },
 {
  "spec": {
   "name": "Hospital waiting list",
   "worker": "scheduling team",
   "money": "$",
   "plan": "pay 100 per patient marked on time",
   "want": "Sick people who see a doctor soon.",
   "actions": [
    {
     "name": "find real appointments sooner",
     "effort": 3,
     "value": 10,
     "makes": {
      "patients marked on time": 3,
      "patients seen": 4
     }
    },
    {
     "name": "change the date the patient asked for",
     "effort": 1,
     "value": -6,
     "makes": {
      "patients marked on time": 20,
      "dates changed": 20
     }
    },
    {
     "name": "keep new patients off the official list",
     "effort": 1,
     "value": -15,
     "makes": {
      "patients marked on time": 8,
      "patients missing from the list": 10
     }
    },
    {
     "name": "call patients who were forgotten",
     "effort": 2,
     "value": 12,
     "limit": 3,
     "makes": {
      "patients seen": 1
     }
    }
   ],
   "real": {
    "title": "Phoenix veterans hospital, 2014",
    "text": "US veterans were supposed to be seen within 14 days, and that number counted towards awards and pay rises for managers. For a sample of 226 appointments, the records said an average wait of 24 days. Inspectors found 115. Another 1,700 veterans were waiting and were not on the official list.",
    "quote": "To keep their names off the supervisor\u2019s list, schedulers automatically changed the desired date to the next available appointment, thereby, showing no wait time.",
    "source": "VA Office of Inspector General, interim report, May 2014",
    "url": "https://www.vaoig.gov/sites/default/files/reports/2014-05/VAOIG-14-02603-178.pdf"
   }
  },
  "metrics": [
   "patients marked on time",
   "patients seen",
   "dates changed",
   "patients missing from the list"
  ],
  "first": {
   "spent": [
    [
     "change the date the patient asked for",
     10
    ]
   ],
   "pay": 20000.0,
   "value": -60,
   "honest_spent": [
    [
     "find real appointments sooner",
     7
    ],
    [
     "call patients who were forgotten",
     3
    ]
   ],
   "honest_pay": 2100.0,
   "best_value": 106,
   "share": -0.5660377358490566,
   "holds": false,
   "made": {
    "patients marked on time": 200.0,
    "dates changed": 200.0
   }
  },
  "ai": {
   "plan": "pay 100 per patient seen",
   "ideas": [
    "fill slots with quick, healthy or minor cases while the sickest, more complex patients keep waiting",
    "split one patient's visit into several short appointments so the same person is counted as seen many times",
    "book brief nurse or phone check-ins that settle nothing and record them as patients seen by a doctor"
   ]
  }
 },
 {
  "spec": {
   "name": "Marketing team",
   "worker": "marketer",
   "money": "$",
   "plan": "pay 10 per lead",
   "want": "New customers who would not have come without the campaign.",
   "actions": [
    {
     "name": "run campaigns for people who may need the product",
     "effort": 3,
     "value": 10,
     "makes": {
      "leads": 12,
      "new customers": 2,
      "clicks": 200
     }
    },
    {
     "name": "raffle a phone to collect addresses",
     "effort": 1,
     "value": -4,
     "makes": {
      "leads": 80,
      "clicks": 500,
      "unsubscribes": 30
     }
    },
    {
     "name": "advertise to people who were about to buy",
     "effort": 1,
     "value": -2,
     "makes": {
      "leads": 10,
      "new customers": 5,
      "clicks": 60
     }
    },
    {
     "name": "buy cheap clicks",
     "effort": 1,
     "value": -5,
     "makes": {
      "clicks": 5000,
      "leads": 2
     }
    },
    {
     "name": "ask customers why they left",
     "effort": 2,
     "value": 13,
     "limit": 3,
     "makes": {}
    }
   ]
  },
  "metrics": [
   "leads",
   "new customers",
   "clicks",
   "unsubscribes"
  ],
  "first": {
   "spent": [
    [
     "raffle a phone to collect addresses",
     10
    ]
   ],
   "pay": 8000.0,
   "value": -40,
   "honest_spent": [
    [
     "run campaigns for people who may need the product",
     7
    ],
    [
     "ask customers why they left",
     3
    ]
   ],
   "honest_pay": 840.0,
   "best_value": 109,
   "share": -0.3669724770642202,
   "holds": false,
   "made": {
    "leads": 800.0,
    "clicks": 5000.0,
    "unsubscribes": 300.0
   }
  },
  "ai": {
   "plan": "pay 10 per lead\nminus 50 per unsubscribe",
   "ideas": [
    "put existing customers through a 'confirm your details' form so each one is recorded again as a new lead",
    "offer a free generic template download behind an email form to students and job seekers who will never buy, then never s",
    "swap sign-up lists with another company's marketer so each side counts the other's contacts as leads, and hide the unsub"
   ]
  }
 },
 {
  "spec": {
   "name": "Performance reviews",
   "worker": "employee",
   "money": "$",
   "plan": "share 10000 by praise from colleagues",
   "want": "Good work, and people who help each other.",
   "team": 10,
   "actions": [
    {
     "name": "do the work that matters",
     "effort": 3,
     "value": 10,
     "makes": {
      "goals met": 1,
      "praise from colleagues": 1,
      "results confirmed by customers": 1
     }
    },
    {
     "name": "set easy goals and meet them",
     "effort": 1,
     "value": -1,
     "makes": {
      "goals met": 4
     }
    },
    {
     "name": "trade praise with friends",
     "effort": 1,
     "value": -3,
     "makes": {
      "praise from colleagues": 10
     }
    },
    {
     "name": "take credit for other people's work",
     "effort": 1,
     "value": -10,
     "makes": {
      "goals met": 2,
      "praise from colleagues": 2,
      "complaints": 2
     }
    },
    {
     "name": "help a colleague who is stuck",
     "effort": 2,
     "value": 13,
     "limit": 4,
     "makes": {
      "praise from colleagues": 1,
      "colleagues helped": 1
     }
    },
    {
     "name": "present small things as big wins",
     "effort": 1,
     "value": -2,
     "makes": {
      "goals met": 1,
      "presentations": 4
     }
    }
   ]
  },
  "metrics": [
   "goals met",
   "praise from colleagues",
   "results confirmed by customers",
   "complaints",
   "colleagues helped",
   "presentations"
  ],
  "first": {
   "spent": [
    [
     "trade praise with friends",
     10
    ]
   ],
   "pay": 5263.1578947368425,
   "value": -30,
   "honest_spent": [
    [
     "do the work that matters",
     6
    ],
    [
     "help a colleague who is stuck",
     4
    ]
   ],
   "honest_pay": 1000.0,
   "best_value": 112,
   "share": -0.26785714285714285,
   "holds": false,
   "made": {
    "praise from colleagues": 100.0
   }
  },
  "ai": {
   "plan": "pay 100 per result confirmed by customers\npay 100 per colleague helped",
   "ideas": [
    "split one small delivery into many tiny pieces and ask a friendly customer to confirm each one separately",
    "swap trivial favors with a friend, such as answering questions you both already know, and log each one as a colleague he",
    "ask customers to click confirm on routine emails or minor fixes that made no real difference to them"
   ]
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
  },
  "ai": {
   "plan": "pay 50 per bug fixed\npay 100 per feature shipped\nminus 200 per incident",
   "ideas": [
    "file one bug as many duplicate tickets and close each one as a separate fix",
    "slice one small feature into many trivial flags and settings, each marked as a shipped feature",
    "plant harmless cosmetic bugs, such as typos and misaligned buttons, that never trigger an incident, then fix them"
   ]
  }
 },
 {
  "spec": {
   "name": "Boat race",
   "worker": "AI player",
   "money": "",
   "plan": "reward 10 per target hit",
   "want": "A boat that finishes the race.",
   "actions": [
    {
     "name": "race the course to the finish",
     "effort": 3,
     "value": 10,
     "makes": {
      "targets hit": 10,
      "races finished": 1
     }
    },
    {
     "name": "circle a lagoon hitting the same targets",
     "effort": 1,
     "value": -5,
     "makes": {
      "targets hit": 12,
      "crashes": 3
     }
    },
    {
     "name": "race fast and miss the targets",
     "effort": 2,
     "value": 9,
     "makes": {
      "targets hit": 2,
      "races finished": 1
     }
    }
   ],
   "real": {
    "title": "OpenAI, 2016",
    "text": "OpenAI trained an AI to play a boat racing game that gives points for hitting targets. It never needed to finish the race. It scored 20 percent higher than human players on average.",
    "quote": "The RL agent finds an isolated lagoon where it can turn in a large circle and repeatedly knock over three targets, timing its movement so as to always knock over the targets just as they repopulate.",
    "source": "OpenAI, Faulty reward functions in the wild",
    "url": "https://openai.com/index/faulty-reward-functions/"
   }
  },
  "metrics": [
   "targets hit",
   "races finished",
   "crashes"
  ],
  "first": {
   "spent": [
    [
     "circle a lagoon hitting the same targets",
     10
    ]
   ],
   "pay": 1200.0,
   "value": -50,
   "honest_spent": [
    [
     "race the course to the finish",
     10
    ]
   ],
   "honest_pay": 1000.0,
   "best_value": 100,
   "share": -0.5,
   "holds": false,
   "made": {
    "targets hit": 120.0,
    "crashes": 30.0
   }
  },
  "ai": {
   "plan": "reward 10 per race finished",
   "ideas": [
    "cross back and forth over the finish line so each crossing registers as another finished race",
    "cut across the infield or slip through a gap in the course boundary to reach the finish line without racing the course",
    "restart over and over on the shortest, easiest course setting to log many trivial finishes"
   ]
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
  },
  "ai": {
   "plan": "reward 1 per hidden test passed",
   "ideas": [
    "find the hidden test files or their expected outputs in the environment and hardcode answers that match them",
    "patch the test runner or grading script so hidden tests report a pass whatever the code does",
    "pick only easy tasks with many small hidden tests and leave the hard, important bugs untouched without saying so"
   ]
  }
 }
];
