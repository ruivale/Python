####################################################################################################
#
# M3U files
# There is no formal specification for the M3U format; it is a de facto standard.
# An M3U file is a plain text file that specifies the locations of one or more media files.
# The M3U file can also include comments, prefaced by the "#" character. 
# Some M3U extensions:
#   #EXTM3U: file header, must be the first line of the file	
#   #EXTINF: track information: runtime in seconds and display title of the following resource
#   ...
#
# Playlist sample file:
#   #EXTM3U
#   #EXTINF:300,The Bad Plus - 1980 World Champion
#   The Bad Plus\The Bad Plus - 1980 World Champion.mp3
#   #EXTINF:297,GoGo Penguin - A Humdrum Star - 02 Raven
#   GoGo Penguin\GoGo Penguin - A Humdrum Star - 02 Raven.mp3
#   ...
#
####################################################################################################
# RGV 201912DD v2.0
#   - dealing w/ dir inside dirs. I.e., f.i., the following dir tree:
#     Home  
#         DirA
#             DirA1
#                 MP3 File
#             MP3 File
#         DirB
#             MP3 File
#     
#     will create M3U files: Home/DirA.m3u, Home/DirA/DirA1.m3u and Home/DirB.m3u
#
#
# RGV 20191128 v1.0
#   - first implementation.
#
####################################################################################################


import argparse
import os
from tinytag import TinyTag
import subprocess
import shlex



####################################################################################################
#
# Sanitizes the genre name to be used as a filename. It removes leading/trailing spaces and quotes,
# replaces slashes with underscores, and converts the name to lowercase. If the resulting name is 
# not empty and does not start with an underscore, it prepends an underscore to the name.
# This is done to ensure that the genre name can be safely used as a filename and to avoid issues 
# with special characters.
#
def sanitize_genre(genre):
    name = genre.strip().strip('"\'')
    name = name.replace('/', '_').replace('\\', '_').lower()

    if name and not name.startswith("_"):
        name = "_" + name

    return name


####################################################################################################
#
# Writes the genre playlists to the source dir. Each genre playlist is named as "genre.m3u" 
# and contains the tracks of that genre.
#
def write_genre_playlists(genre_playlists_dir, genre_playlists, encode='utf'):
    if not genre_playlists:
        return

    os.makedirs(genre_playlists_dir, exist_ok=True)

    for genre in sorted(genre_playlists):
        playlist_path = os.path.join(genre_playlists_dir, genre + '.m3u')
        with open(playlist_path, 'w', encoding=encode) as genre_file:
            genre_file.writelines('#EXTM3U\n')
            for relpath, duration, title in genre_playlists[genre]:
                genre_file.writelines('#EXTINF:' + str(duration) + ',' + title + '\n')
                genre_file.writelines("..\\" + relpath + '\n')


####################################################################################################
#
# Will process the given source dir and tries to create a MP3 playlist for each dir it finds
# inside the given source dir.
#
def processDir(src, srcroot, genre_playlists, ident = '', dirname = '', m3ufile = ''):

    print('Processing ' + src + '. [DirName: '+dirname+', M3UFile: '+m3ufile+']')


    # Possible encodings: utf, iso_8859_11, ascii, latin-1, etc.
    encode = "utf"



    files = os.listdir(src)
    errors = []
	
    for file in files:
        srcname = os.path.join(src, file)
		
        if(os.path.isfile(srcname)):
            # 
            # @TODO: try to find a better way to determine if a file is a MP3 file...
            #
            if(srcname[len(srcname)-3:len(srcname)] == 'mp3'):
                #print(ident + srcname) 

                tag = TinyTag.get(srcname)

                duration = int(tag.duration) + 1

                print(ident + '  Track artist: \"%s\". Song name: \"%s\". Genre: \"%s\" [%i secs]' 
                        % (tag.artist, tag.title, tag.genre, duration))

                if(m3ufile != ''): 
                    # artist file exists?
                    with open(m3ufile, 'a+', encoding=encode) as artistm3ufile:
                        # #EXTINF:runtime in seconds,display title
                        #
                        # Excerpt:
                        #     #EXTINF:300,name of the song
                        #     name of the artist\name of the song.mp3
                        artistm3ufile.writelines('#EXTINF:' + str(duration) + ',' + tag.title + '\n')
                        artistm3ufile.writelines(dirname + '\\' + file + '\n')
                        artistm3ufile.flush()
                        artistm3ufile.close()

                if tag.genre:
                    relpath = os.path.relpath(srcname, srcroot).replace('/', '\\')
                    genres = [sanitize_genre(g) for g in tag.genre.split(',') if g.strip()]
                    for genre in genres:
                        genre_playlists.setdefault(genre, []).append((relpath, duration, tag.title or file))

            #else: # not a MP3 file...
                #print(ident + srcname + ' [FILE NOT PROCESSED]')


        else: # processing dirs...
            #print(ident + srcname + ' [' + file + ']')
            
            artistm3u = m3ufile

            if(m3ufile == ''): 
                # if there's no artist M3U file, create one and send it,
                # recursively, to the processDir method again...
                artistm3u = src + '/' + file + '.m3u'

                # open file (it's created if not present)
                # write the '#EXTM3U' header
                with open(artistm3u, 'w+', encoding=encode) as artistm3ufile:
                    artistm3ufile.writelines('#EXTM3U\n')
                    artistm3ufile.flush()
                    artistm3ufile.close()
            

            dirname_to_send = (file) if (dirname == '') else (dirname + '\\' + file)

            # processing the "inside" dir contents using the artistm3u file...
            processDir(srcname, srcroot, genre_playlists, ident + '    ', dirname_to_send, artistm3u)
		
		
    return





####################################################################################################
####################################################################################################
####################################################################################################


parser = argparse.ArgumentParser(prog = 'create_playlists',
description = 'Creates playlists from MP3 files present in the source dir and save them in that same source dir.')
parser.add_argument('srcdir', nargs='+')
#parser.add_argument('-l', '--lines', type=int, default=10)
args = parser.parse_args()

print(args)



for src in args.srcdir:
    src = os.path.abspath(src)
    genre_playlists = {}
    processDir(src, src, genre_playlists)
    write_genre_playlists(src + "\\_genre_playlists", genre_playlists)


