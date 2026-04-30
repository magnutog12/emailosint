## To run:

# Install dependencies
pipx install .

# Run
usage: emailosint [-h] [--only-used] [--no-color] [--no-clear] [-NP] [-C] [-T TIMEOUT] [-c CONCURRENCY]
                  [--no-progress] [-v]
                  email
 
Run emailosint --help to see further usage

# Example

emailosint johndoe@gmail.com

***********************
   johndoe@gmail.com
***********************
[-] armurerie-auxerre.com
[-] caringbridge.org
[x] clickup.com
[-] codepen.io
[-] deliveroo.com
[-] diigo.com
[+] duolingo.com  AvatarUrl: https://simg-ssl.duolingo.com/avatar/default_2
[!] ebay.com  Error: unexpected response (200)
[-] evernote.com
[-] firefox.com
[-] flickr.com
[+] github.com  Username: johndoe2013 / ProfileUrl: https://github.com/johndoe2013 / AvatarUrl: https://avatars.githubusercontent.com/u/6045800?v=4 / Followers: 5 / AccountCreated: 2013-11-27
[-] gravatar.com
[-] news.ycombinator.com
[x] imgur.com
[-] keybase.io
[-] komoot.com
[-] mail.ru
[-] mastodon.social
[-] notion.so
[x] office365.com
[-] rambler.ru
[+] reddit.com  pivotedFromUsername: johndoe2013 / Username: johndoe2013 / ProfileUrl: https://reddit.com/user/johndoe2013 / AvatarUrl: https://www.redditstatic.com/avatars/defaults/v2/avatar_default_2.png / Karma: 1 / AccountCreated: 2012-09-29
[+] spotify.com
[-] stackoverflow.com
[-] tellonym.me
[-] tumblr.com
[+] twitch.tv  pivotedFromUsername: johndoe2013 / Username: johndoe2013 / ProfileUrl: https://twitch.tv/johndoe2013 / UserId: 817898232
[+] twitter.com
[x] vrbo.com
[-] wattpad.com

[+] used, [-] not used, [x] rate-limited, [!] error
25 websites checked in 4.11s