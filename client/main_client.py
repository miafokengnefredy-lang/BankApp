#!/usr/bin/env python3
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from client.network_client import NetworkClient
from client.gui import BankClientGUI

def main():
    client = NetworkClient()
    gui = BankClientGUI(client)
    gui.run()

if __name__ == '__main__':
    main()
