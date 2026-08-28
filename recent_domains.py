# -*- coding: utf-8 -*-
# Python 2.7.x
# ==============================================================
#              QANATOR RECENT DOMAIN EXTRACTOR
# ==============================================================
#
# Random Filename Every Refresh
# Automatic Retry & Connection Handling
#
# Author : Rizskyzii
# GitHub : https://github.com/rizskyzii
#
# "Because apparently, manually checking websites wasn't
#  painful enough already."
#
# ==============================================================
# NOTE:
# This tool is intended for legitimate research, monitoring,
# and authorised domain-data collection.
# ==============================================================

import urllib2
import re
import time
import os
import sys
import socket
import logging
import random
import string
from datetime import datetime


# ==============================================================
# PROGRAM CONFIGURATION
# ==============================================================

URL = "https://qanator.com/recent"

# Refresh interval in seconds
INTERVAL = 2

# Log file
LOG_FILE = "extractor.log"

# Clear the console on every refresh
CLEAR_SCREEN = True

# Maximum number of retry attempts
MAX_RETRIES = 3

# Delay between retry attempts
RETRY_DELAY = 2

# Random filename length
FILENAME_LENGTH = 10


# ==============================================================
# PROGRAM INFORMATION
# ==============================================================

PROGRAM_NAME = "QANATOR RECENT DOMAIN EXTRACTOR"
PROGRAM_VERSION = "2.0"
PROGRAM_AUTHOR = "Rizskyzii"
PROGRAM_GITHUB = "https://github.com/rizskyzii"


# ==============================================================
# GLOBAL SOCKET TIMEOUT
# ==============================================================

# Prevent the program from sitting around forever
# waiting for a server that has apparently gone for a smoko.
socket.setdefaulttimeout(15)


# ==============================================================
# HTTP HEADERS
# ==============================================================

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 "
        "Chrome/120.0 Safari/537.36"
    ),
    "Connection": "close"
}


# ==============================================================
# LOGGING
# ==============================================================

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)


def log_info(message):
    logging.info(message)
    print "[INFO] %s" % message


def log_error(message):
    logging.error(message)
    print "[ERROR] %s" % message


# ==============================================================
# CLEAR SCREEN
# ==============================================================

def clear_screen():

    if CLEAR_SCREEN:

        os.system(
            "cls" if os.name == "nt" else "clear"
        )


# ==============================================================
# GENERATE RANDOM FILENAME
# ==============================================================

def generate_random_filename():

    chars = string.ascii_lowercase + string.digits

    filename = ''.join(
        random.choice(chars)
        for _ in range(FILENAME_LENGTH)
    )

    return filename + ".txt"


# ==============================================================
# EXTRACT DOMAINS
# ==============================================================

def get_domains(retry_count=0):

    response = None

    try:

        # ------------------------------------------------------
        # Build HTTP request
        # ------------------------------------------------------

        request = urllib2.Request(
            URL,
            headers=HEADERS
        )


        # ------------------------------------------------------
        # Open connection
        # ------------------------------------------------------

        response = urllib2.urlopen(request)

        html = response.read()


        # ------------------------------------------------------
        # Close connection
        # ------------------------------------------------------

        response.close()
        response = None


        # ------------------------------------------------------
        # Domain pattern
        # ------------------------------------------------------

        pattern = re.compile(
            r'href=["\'](?:https?://)?'
            r'([a-zA-Z0-9-]+(?:\.[a-zA-Z0-9-]+)*)'
            r'\.qanator\.com',
            re.I
        )


        # ------------------------------------------------------
        # Extract domains
        # ------------------------------------------------------

        domains = []

        for match in pattern.findall(html):

            domain = match.strip().lower()


            # --------------------------------------------------
            # Remove www.
            # --------------------------------------------------

            if domain.startswith("www."):

                domain = domain[4:]


            # --------------------------------------------------
            # Basic validation
            # --------------------------------------------------

            if "." in domain and re.match(
                r"^[a-z0-9.-]+$",
                domain
            ):

                if domain not in domains:

                    domains.append(domain)


        # ------------------------------------------------------
        # Nothing found
        # ------------------------------------------------------

        if not domains:

            log_info(
                "No domains found. "
                "The internet appears to be having a quiet one."
            )


        return domains, None


    # ==========================================================
    # HTTP ERROR
    # ==========================================================

    except urllib2.HTTPError as error:

        if response:

            try:
                response.close()
            except:
                pass


        # ------------------------------------------------------
        # 401 / 403
        # ------------------------------------------------------

        if error.code in (401, 403):

            return [], (
                "HTTP %d %s "
                "(access denied - looks like we're not "
                "on the guest list, mate)"
                % (
                    error.code,
                    error.reason
                )
            )


        # ------------------------------------------------------
        # SERVER ERROR
        # ------------------------------------------------------

        elif error.code >= 500:

            if retry_count < MAX_RETRIES:

                log_info(
                    "HTTP %d detected. "
                    "Server is having a bit of a meltdown. "
                    "Retry attempt %d..."
                    % (
                        error.code,
                        retry_count + 1
                    )
                )

                time.sleep(RETRY_DELAY)

                return get_domains(
                    retry_count + 1
                )


            else:

                return [], (
                    "HTTP %d after %d attempts. "
                    "The server has officially had enough."
                    % (
                        error.code,
                        MAX_RETRIES
                    )
                )


        # ------------------------------------------------------
        # OTHER HTTP ERRORS
        # ------------------------------------------------------

        else:

            return [], (
                "HTTP %d: %s"
                % (
                    error.code,
                    error.reason
                )
            )


    # ==========================================================
    # URL / SOCKET ERROR
    # ==========================================================

    except (
        urllib2.URLError,
        socket.timeout,
        socket.error
    ) as error:

        if response:

            try:
                response.close()
            except:
                pass


        # ------------------------------------------------------
        # Retry
        # ------------------------------------------------------

        if retry_count < MAX_RETRIES:

            log_info(
                "Connection error: %s"
                % str(error)
            )

            log_info(
                "The internet may have gone for a smoko. "
                "Retry attempt %d..."
                % (
                    retry_count + 1
                )
            )

            time.sleep(RETRY_DELAY)

            return get_domains(
                retry_count + 1
            )


        # ------------------------------------------------------
        # Retry limit reached
        # ------------------------------------------------------

        else:

            return [], (
                "Connection failed after %d attempts: %s"
                % (
                    MAX_RETRIES,
                    str(error)
                )
            )


    # ==========================================================
    # UNEXPECTED ERROR
    # ==========================================================

    except Exception as error:

        if response:

            try:
                response.close()
            except:
                pass


        return [], (
            "Unexpected error: %s"
            % str(error)
        )


# ==============================================================
# SAVE DOMAINS
# ==============================================================

def save_domains(domains, filename):

    try:

        with open(filename, "w") as file:

            for domain in domains:

                file.write(
                    domain + "\n"
                )


        return None


    except Exception as error:

        return (
            "Failed to save file: %s"
            % str(error)
        )


# ==============================================================
# DISPLAY PROGRAM HEADER
# ==============================================================

def show_header():

    print ""
    print "=" * 72
    print "        QANATOR RECENT DOMAIN EXTRACTOR"
    print "        Random Filename Edition"
    print "-" * 72
    print "        Version : %s" % PROGRAM_VERSION
    print "        Author  : %s" % PROGRAM_AUTHOR
    print "        GitHub  : %s" % PROGRAM_GITHUB
    print "-" * 72
    print "        'Because apparently, manually checking"
    print "         websites wasn't painful enough already.'"
    print "=" * 72


# ==============================================================
# MAIN PROGRAM
# ==============================================================

def main():

    global INTERVAL


    # ==========================================================
    # COMMAND-LINE ARGUMENT
    # ==========================================================

    if len(sys.argv) > 1:

        try:

            INTERVAL = int(
                sys.argv[1]
            )

        except:

            pass


    # ==========================================================
    # START LOGGING
    # ==========================================================

    log_info("=" * 60)

    log_info(
        "%s v%s started"
        % (
            PROGRAM_NAME,
            PROGRAM_VERSION
        )
    )

    log_info(
        "Author: %s"
        % PROGRAM_AUTHOR
    )

    log_info(
        "GitHub: %s"
        % PROGRAM_GITHUB
    )

    log_info(
        "URL: %s"
        % URL
    )

    log_info(
        "Refresh interval: %d seconds"
        % INTERVAL
    )


    # ==========================================================
    # START-UP SCREEN
    # ==========================================================

    clear_screen()

    show_header()


    print ""
    print "  Configuration"
    print "  " + "-" * 40
    print "  URL        : %s" % URL
    print "  Interval   : %s seconds" % INTERVAL
    print "  Filename   : Random"
    print "  Length     : %s characters" % FILENAME_LENGTH
    print "  Log file   : %s" % LOG_FILE
    print ""


    print "-" * 72
    print "  Starting in 2 seconds..."
    print "  Grab a cuppa. The computer has work to do."
    print "  Press Ctrl+C to stop."
    print "-" * 72


    time.sleep(2)


    # ==========================================================
    # PROGRAM VARIABLES
    # ==========================================================

    loop_count = 0

    last_success_time = None

    last_filename = None


    # ==========================================================
    # MAIN LOOP
    # ==========================================================

    while True:

        loop_count += 1


        try:

            # --------------------------------------------------
            # REQUEST STATUS
            # --------------------------------------------------

            sys.stdout.write(
                "\r[%s] Loop #%s: "
                "Fetching data...                         "
                % (
                    time.strftime("%H:%M:%S"),
                    loop_count
                )
            )

            sys.stdout.flush()


            # --------------------------------------------------
            # FETCH DOMAINS
            # --------------------------------------------------

            domains, error = get_domains()


            save_error = None

            current_filename = None


            # ==================================================
            # SUCCESSFUL REQUEST
            # ==================================================

            if error is None:

                # ------------------------------------------------
                # Generate a new random filename
                # ------------------------------------------------

                current_filename = (
                    generate_random_filename()
                )


                # ------------------------------------------------
                # Save results
                # ------------------------------------------------

                save_error = save_domains(
                    domains,
                    current_filename
                )


                if save_error is None:

                    last_success_time = (
                        datetime.now()
                    )

                    last_filename = (
                        current_filename
                    )


                    log_info(
                        "Loop #%d: Success - "
                        "%d domains saved to %s"
                        % (
                            loop_count,
                            len(domains),
                            current_filename
                        )
                    )


                else:

                    log_error(
                        "Loop #%d: %s"
                        % (
                            loop_count,
                            save_error
                        )
                    )


            # ==================================================
            # REFRESH DISPLAY
            # ==================================================

            clear_screen()

            show_header()


            print ""
            print "  LOOP       : #%s" % loop_count
            print "  URL        : %s" % URL
            print "  REFRESH    : %s seconds" % INTERVAL


            # --------------------------------------------------
            # Status
            # --------------------------------------------------

            if error is None:

                print "  STATUS     : SUCCESS"

            else:

                print "  STATUS     : ERROR"


            # --------------------------------------------------
            # Last successful run
            # --------------------------------------------------

            if last_success_time:

                print (
                    "  LAST SUCCESS : %s"
                    % last_success_time.strftime(
                        "%H:%M:%S"
                    )
                )


            # --------------------------------------------------
            # Latest filename
            # --------------------------------------------------

            if last_filename:

                print (
                    "  LATEST FILE  : %s"
                    % last_filename
                )


            print "=" * 72


            # ==================================================
            # ERROR DISPLAY
            # ==================================================

            if error:

                print ""

                print (
                    "[!] %s"
                    % error
                )


                log_error(
                    "Loop #%d: %s"
                    % (
                        loop_count,
                        error
                    )
                )


                # ------------------------------------------------
                # Access denied
                # ------------------------------------------------

                if (
                    "401" in error
                    or
                    "403" in error
                ):

                    print ""

                    print (
                        "[!] Access has been denied."
                    )

                    print (
                        "[!] Looks like we're not on "
                        "the guest list, mate."
                    )

                    print (
                        "[!] Taking a 60-second breather."
                    )


                    wait_time = 60


                # ------------------------------------------------
                # Other errors
                # ------------------------------------------------

                else:

                    wait_time = INTERVAL


            # ==================================================
            # SUCCESS DISPLAY
            # ==================================================

            else:

                print ""

                print (
                    "  DOMAIN COUNT : %s"
                    % len(domains)
                )


                # ------------------------------------------------
                # Save error
                # ------------------------------------------------

                if save_error:

                    print ""

                    print (
                        "[!] %s"
                        % save_error
                    )


                print ""

                print "-" * 72


                # ------------------------------------------------
                # Display domains
                # ------------------------------------------------

                if domains:

                    show = domains[:50]


                    for domain in show:

                        print "  " + domain


                    # ------------------------------------------------
                    # More domains available
                    # ------------------------------------------------

                    if len(domains) > 50:

                        print ""

                        print (
                            "  ... and %s more domains."
                            % (
                                len(domains) - 50
                            )
                        )

                        print (
                            "  Have a look in: %s"
                            % current_filename
                        )


                # ------------------------------------------------
                # No domains
                # ------------------------------------------------

                else:

                    print (
                        "  No domains found."
                    )

                    print (
                        "  Either Qanator is quiet, "
                        "or the domains are playing hide-and-seek."
                    )


                wait_time = INTERVAL


            # ==================================================
            # FOOTER
            # ==================================================

            print ""

            print "=" * 72

            print (
                "  Author : %s"
                % PROGRAM_AUTHOR
            )

            print (
                "  GitHub : %s"
                % PROGRAM_GITHUB
            )

            print "=" * 72


            print ""

            print (
                "  Press Ctrl+C to exit."
            )

            print (
                "  Next refresh in %s seconds."
                % wait_time
            )

            print (
                "  Time for a cuppa. Again."
            )

            print ""


            # ==================================================
            # COUNTDOWN
            # ==================================================

            for i in range(
                wait_time,
                0,
                -1
            ):

                sys.stdout.write(
                    "\r  Waiting %s seconds..."
                    "                         "
                    % i
                )

                sys.stdout.flush()

                time.sleep(1)


            # --------------------------------------------------
            # Clear countdown line
            # --------------------------------------------------

            sys.stdout.write(
                "\r" + " " * 60 + "\r"
            )

            sys.stdout.flush()


        # ======================================================
        # KEYBOARD INTERRUPT
        # ======================================================

        except KeyboardInterrupt:

            raise


        # ======================================================
        # UNEXPECTED LOOP ERROR
        # ======================================================

        except Exception as error:

            clear_screen()

            log_error(
                "Loop #%d: Unexpected error: %s"
                % (
                    loop_count,
                    str(error)
                )
            )


            print ""

            print "=" * 72

            print (
                "  [!] UNEXPECTED ERROR "
                "IN LOOP #%s"
                % loop_count
            )

            print "-" * 72

            print (
                "  %s"
                % error
            )

            print ""

            print (
                "  The computer has encountered "
                "a little existential crisis."
            )

            print (
                "  Waiting 10 seconds before trying again."
            )

            print "=" * 72


            time.sleep(10)


# ==============================================================
# PROGRAM ENTRY POINT
# ==============================================================

if __name__ == "__main__":

    try:

        main()


    # ==========================================================
    # MANUAL STOP
    # ==========================================================

    except KeyboardInterrupt:

        print ""
        print ""

        print "=" * 72

        print "  PROGRAM STOPPED"
        print "-" * 72

        print (
            "  Fair dinkum, we're done here."
        )

        print (
            "  No dramas, mate. See you next run."
        )

        print ""

        print (
            "  Author : %s"
            % PROGRAM_AUTHOR
        )

        print (
            "  GitHub : %s"
            % PROGRAM_GITHUB
        )

        print "=" * 72

        print ""


        log_info(
            "Program stopped by the user."
        )

        sys.exit(0)


    # ==========================================================
    # FATAL ERROR
    # ==========================================================

    except Exception as error:

        print ""
        print ""

        print "=" * 72

        print "  [FATAL ERROR]"

        print "-" * 72

        print (
            "  %s"
            % error
        )

        print "-" * 72

        print (
            "  Well... that wasn't supposed to happen."
        )

        print (
            "  Even the computer looks disappointed."
        )

        print ""

        print (
            "  Author : %s"
            % PROGRAM_AUTHOR
        )

        print (
            "  GitHub : %s"
            % PROGRAM_GITHUB
        )

        print "=" * 72

        print ""


        log_error(
            "Fatal error: %s"
            % str(error)
        )

        sys.exit(1)